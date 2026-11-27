"""
GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning - Gujarat
==========================================================================================
Official-data pipeline (Python/GeoPandas mirror of docs/qgis_workflow.md).

Data hierarchy (every number in outputs/ carries one of these tags):
  OFFICIAL  - published by a Government of India body, used as printed
              S1 Ministry of Textiles (2026) "Mapping of Textile Waste Value Chain in India"
              S2 MoSPI Annual Survey of Industries 2022-23, Vol. I
  DERIVED   - arithmetic on official figures only (e.g. Gujarat share x national waste)
  MODELLED  - allocation where no official figure is published (non-Surat cluster split,
              estate coordinates, candidate hub sites)

Steps
  1. Gujarat waste total (DERIVED) and Surat anchor (OFFICIAL); split of the remainder (MODELLED)
  2. Fabric Waste Hotspot Index (FWHI) and Top-8 ranking
  3. Kernel density surface
  4. Getis-Ord Gi* on district totals
  5. Buffer and proximity analysis
  6. Road-network p-median location-allocation of recycling hubs (OSRM / OpenStreetMap)
  7. Three-tier routing on the road network + baseline "everything to Panipat"
  8. Thematic maps, charts and tables -> outputs/

Run from the project root:  python analysis/run_analysis.py
OSRM responses are cached in data/processed/osrm_cache.json so reruns work offline.
"""
from __future__ import annotations

import glob
import os
import itertools
import json
import math
import time
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely import contains_xy
from shapely.geometry import LineString, Point

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
RAW, OFF, PROC = ROOT / "data/raw", ROOT / "data/official", ROOT / "data/processed"
SLIDE = os.environ.get("SLIDE_MAPS") == "1"   # title-free variants for the deck -> outputs/maps/slide
MAPS, TABLES, CHARTS = ROOT / ("outputs/maps/slide" if SLIDE else "outputs/maps"), ROOT / "outputs/tables", ROOT / "outputs/charts"
for d in (PROC, MAPS, TABLES, CHARTS):
    d.mkdir(parents=True, exist_ok=True)

UTM = "EPSG:32643"
DAYS = 365                     # TPD <-> tonnes/year conversion (MoT reports TPD on a daily basis)
PANIPAT = (76.968, 29.391)     # lon, lat - national recycling hub where most pre-consumer waste goes (S1 p.36)

# ----------------------------------------------------------------- visual system ("Indigo Vat")
for f in glob.glob(str(ROOT / "presentation/fonts/*.ttf")):
    font_manager.fontManager.addfont(f)
SERIF, SANS, MONO = "Instrument Serif", "Atkinson Hyperlegible", "IBM Plex Mono"
BG, LAND, EDGE, TEXT, MUTED = "#0B1026", "#172452", "#2E3F78", "#F4F1EA", "#A4ACCB"
HOT, GOLD, MINT, ROSE = "#FF6A3D", "#F5B841", "#3DDCB4", "#E85D9E"
plt.rcParams.update({"font.family": SANS, "font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": EDGE,
                     "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})

# ============================================================== 1. official waste base
stage = pd.read_csv(OFF / "mot_2026_national_preconsumer_by_stage.csv").set_index("fibre").loc["Total"]
asi = pd.read_csv(OFF / "asi_2022_23_textiles_gujarat_vs_india.csv")
facts = pd.read_csv(OFF / "official_cluster_facts.csv").set_index("fact_id")


def out(nics, geo):
    return asi[asi.nic.isin(nics) & (asi.geography == geo)].total_output_lakh_inr.sum()


share_tex = out([131, 139], "Gujarat") / out([131, 139], "All India")      # DERIVED (S2)
share_app = out([141], "Gujarat") / out([141], "All India")                # DERIVED (S2)
national_tex_kt = stage.spinning_waste_kt + stage.yarn_waste_kt + stage.fabric_production_waste_kt  # OFFICIAL (S1)
national_gar_kt = stage.garmenting_waste_kt                                                      # OFFICIAL (S1)
guj_kt = national_tex_kt * share_tex + national_gar_kt * share_app        # DERIVED
guj_tpd = guj_kt * 1000 / DAYS
surat_tpd = float(facts.loc["F05", "value"])                               # OFFICIAL (S1 p.37)
rest_tpd = max(guj_tpd - surat_tpd, 0)

cl = pd.read_csv(RAW / "textile_clusters.csv")
# modelled activity profile -> relative weight among non-Surat clusters
F = {"spinning_tpd": 0.06, "weaving_tpd": 0.02, "processing_tpd": 0.035, "garment_tpd": 0.15}
cl["activity_weight"] = sum(cl[a] * f for a, f in F.items())
non_surat = cl.cluster_id != "C01"
cl.loc[~non_surat, "waste_tpd"] = surat_tpd
cl.loc[non_surat, "waste_tpd"] = rest_tpd * cl.loc[non_surat, "activity_weight"] / cl.loc[non_surat, "activity_weight"].sum()
cl["waste_tpd"] = cl["waste_tpd"].round(1)
cl["waste_tpa"] = (cl["waste_tpd"] * DAYS).round(-1)
cl["data_status"] = np.where(non_surat, "MODELLED split of DERIVED state total", "OFFICIAL (MoT 2026)")
cl["hard_share"] = ((cl.processing_tpd * 0.035 + cl.garment_tpd * 0.15 * 0.5) / cl.activity_weight).fillna(0)
cl.loc[~non_surat, "hard_share"] = 0.90   # S1: 90% polyester - hardest stream for T2T recycling
cl["recycling_gap"] = (1 - cl.existing_recycling_capacity_tpd / cl.waste_tpd).clip(0, 1)

base_summary = pd.DataFrame([
    ["National pre-consumer waste, textile stages (spinning+yarn+fabric)", round(national_tex_kt), "kt/yr", "OFFICIAL", "S1 p.30-31"],
    ["National garmenting waste", round(national_gar_kt), "kt/yr", "OFFICIAL", "S1 p.31"],
    ["Gujarat share of India textile output (NIC 13)", round(share_tex * 100, 1), "%", "DERIVED", "S2 T1, T2"],
    ["Gujarat share of India apparel output (NIC 141)", round(share_app * 100, 1), "%", "DERIVED", "S2 T1, T2"],
    ["Gujarat pre-consumer textile waste", round(guj_kt, 1), "kt/yr", "DERIVED", "S1 x S2"],
    ["Gujarat pre-consumer textile waste", round(guj_tpd), "t/day", "DERIVED", "S1 x S2"],
    ["Surat cluster textile waste", surat_tpd, "t/day", "OFFICIAL", "S1 p.37"],
    ["Surat share of Gujarat", round(surat_tpd / guj_tpd * 100, 1), "%", "DERIVED", ""],
    ["Rest of Gujarat (14 clusters)", round(rest_tpd), "t/day", "DERIVED", ""],
], columns=["indicator", "value", "unit", "status", "source"])
base_summary.to_csv(TABLES / "t0_official_waste_base.csv", index=False)

# ============================================================== 2. FWHI + ranking
mm = lambda s: (s - s.min()) / (s.max() - s.min())
cl["FWHI"] = (100 * (0.70 * mm(np.sqrt(cl.waste_tpd)) + 0.20 * mm(cl.hard_share) + 0.10 * mm(cl.recycling_gap))).round(1)
cl = cl.sort_values(["waste_tpd", "FWHI"], ascending=False).reset_index(drop=True)  # rank = volume contributed
cl["rank"] = np.arange(1, len(cl) + 1)
SHORT = {"C01": "Surat", "C02": "Ahmedabad", "C03": "Kutch (Anjar)", "C04": "Vapi–Valsad", "C05": "Bharuch–Ankleshwar",
         "C06": "Rajkot", "C07": "Jetpur", "C08": "Kalol–Gandhinagar", "C09": "Vadodara–Savli", "C10": "Navsari–Bardoli",
         "C11": "Mehsana–Kadi", "C12": "Surendranagar", "C13": "Bhavnagar", "C14": "Himmatnagar", "C15": "Kheda–Nadiad"}
cl["short"] = cl.cluster_id.map(SHORT)
TOP_N = 8
cl["top8"] = cl["rank"] <= TOP_N
cl["tier"] = np.select([cl.waste_tpd >= 100, cl["rank"] <= TOP_N], ["Critical", "High"], "Moderate")
total = cl.waste_tpd.sum()
cl["share_pct"] = (cl.waste_tpd / total * 100).round(1)
gcl = gpd.GeoDataFrame(cl, geometry=gpd.points_from_xy(cl.lon, cl.lat), crs=4326)
gcl.to_file(PROC / "clusters_ranked.geojson", driver="GeoJSON")
cl[["rank", "cluster_id", "short", "cluster", "district", "dominant_activity", "waste_tpd", "waste_tpa", "share_pct",
    "hard_share", "recycling_gap", "FWHI", "tier", "data_status"]].to_csv(TABLES / "t1_cluster_ranking.csv", index=False)

ss = pd.read_csv(RAW / "sub_sites.csv").merge(cl[["cluster_id", "waste_tpd", "short", "rank"]], on="cluster_id")
ss["site_waste_tpd"] = (ss.share * ss.waste_tpd).round(2)
gss = gpd.GeoDataFrame(ss, geometry=gpd.points_from_xy(ss.lon, ss.lat), crs=4326)
gss.to_file(PROC / "waste_generator_sites.geojson", driver="GeoJSON")

dist = gpd.read_file(RAW / "gujarat_districts.geojson")[["district", "geometry"]]
dist["geometry"] = dist.geometry.make_valid()
dist_u = dist.to_crs(UTM)
dist_u["geometry"] = dist_u.geometry.make_valid().buffer(0)
state_u = dist_u.dissolve()
STATE = state_u.geometry.iloc[0]
gss_u, gcl_u = gss.to_crs(UTM), gcl.to_crs(UTM)

# ============================================================== 3. KDE
xmin, ymin, xmax, ymax = state_u.total_bounds
res, bw = 2500, 20_000
gx, gy = np.meshgrid(np.arange(xmin, xmax, res), np.arange(ymin, ymax, res))
dens = np.zeros_like(gx, dtype=float)
for p, w in zip(gss_u.geometry, gss_u.site_waste_tpd):
    dens += w * np.exp(-((gx - p.x) ** 2 + (gy - p.y) ** 2) / (2 * bw ** 2))
dens /= (2 * math.pi * bw ** 2) / 1e6
inside = contains_xy(STATE, gx.ravel(), gy.ravel()).reshape(gx.shape)
dens_m = np.where(inside, dens, np.nan)

# ============================================================== 4. Gi*
dw = gpd.sjoin(gcl_u[["waste_tpd", "geometry"]], dist_u, predicate="within").groupby("district").waste_tpd.sum()
dist_u["waste_tpd"] = dist_u.district.map(dw).fillna(0)
x = dist_u.waste_tpd.values
n = len(x)
geoms = dist_u.geometry.buffer(500).values
Wm = np.array([[1.0 if (i == j or geoms[i].intersects(geoms[j])) else 0.0 for j in range(n)] for i in range(n)])
xbar, s = x.mean(), math.sqrt((x ** 2).mean() - x.mean() ** 2)
gi = [((Wm[i] * x).sum() - xbar * Wm[i].sum()) / (s * math.sqrt((n * (Wm[i] ** 2).sum() - Wm[i].sum() ** 2) / (n - 1))) for i in range(n)]
dist_u["GiZ"] = np.round(gi, 2)
dist_u["gi_class"] = pd.cut(dist_u.GiZ, [-99, -1.65, 1.65, 1.96, 2.58, 99],
                            labels=["Cold spot", "Not significant", "Hot spot 90%", "Hot spot 95%", "Hot spot 99%"])
dist_u.drop(columns="geometry").sort_values("GiZ", ascending=False).to_csv(TABLES / "t2_district_getis_ord.csv", index=False)
dist_u.to_crs(4326).to_file(PROC / "districts_gi.geojson", driver="GeoJSON")

# ============================================================== 5. buffers
top_u = gcl_u[gcl_u.top8]
buf = []
for r in (10_000, 25_000, 50_000):
    zone = top_u.buffer(r).union_all()
    cov = gss_u[gss_u.within(zone)].site_waste_tpd.sum()
    buf.append({"buffer_km": r // 1000, "area_km2": round(zone.intersection(STATE).area / 1e6),
                "waste_captured_tpd": round(cov, 1), "pct_of_state_waste": round(cov / total * 100, 1)})
buf = pd.DataFrame(buf)
buf.to_csv(TABLES / "t3_buffer_analysis.csv", index=False)

# ============================================================== 6. OSRM road network
CACHE_F = PROC / "osrm_cache.json"
CACHE = json.loads(CACHE_F.read_text()) if CACHE_F.exists() else {}
OSRM = "https://router.project-osrm.org"


def _get(url):
    if url in CACHE:
        return CACHE[url]
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 200 and r.json().get("code") == "Ok":
                CACHE[url] = r.json(); time.sleep(0.4)
                CACHE_F.write_text(json.dumps(CACHE))
                return CACHE[url]
        except requests.RequestException:
            pass
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"OSRM failed: {url[:120]}")


def ll(g):  # utm point -> "lon,lat"
    p = gpd.GeoSeries([g], crs=UTM).to_crs(4326).iloc[0]
    return f"{p.x:.5f},{p.y:.5f}"


def road_km_matrix(src, dst):
    coords = src + dst
    url = (f"{OSRM}/table/v1/driving/{';'.join(coords)}?annotations=distance"
           f"&sources={';'.join(map(str, range(len(src))))}&destinations={';'.join(map(str, range(len(src), len(coords))))}")
    return np.array(_get(url)["distances"], dtype=float) / 1000


def road_route(a, b):
    j = _get(f"{OSRM}/route/v1/driving/{a};{b}?overview=full&geometries=geojson")
    rt = j["routes"][0]
    return rt["distance"] / 1000, rt["duration"] / 3600, rt["geometry"]["coordinates"]


fac = pd.read_csv(RAW / "candidate_facilities.csv")
gfac = gpd.GeoDataFrame(fac, geometry=gpd.points_from_xy(fac.lon, fac.lat), crs=4326).to_crs(UTM)
hubs_c = gfac[gfac["type"] == "candidate_hub"].reset_index(drop=True)
kilns = gfac[gfac["type"] == "co_processing"].reset_index(drop=True)
site_ll = [ll(g) for g in gss_u.geometry]
hub_ll = [ll(g) for g in hubs_c.geometry]
D = road_km_matrix(site_ll, hub_ll)                     # 41 estates x 10 candidate hubs (road km)
wv = gss_u.site_waste_tpd.values
pm, best = [], {}
for k in range(1, 7):
    cbest = min(((wv * D[:, list(c)].min(axis=1)).sum(), c) for c in itertools.combinations(range(len(hubs_c)), k))
    best[k] = cbest
    pm.append({"k_hubs": k, "tonne_km_per_day": round(cbest[0]), "avg_haul_km": round(cbest[0] / wv.sum(), 1),
               "hubs": "; ".join(hubs_c.loc[list(cbest[1]), "site"])})
pm = pd.DataFrame(pm)
K = next((k for k in range(1, 6) if (pm.avg_haul_km[k - 1] - pm.avg_haul_km[k]) / pm.avg_haul_km[k - 1] < 0.15), 6)
pm["selected"] = pm.k_hubs == K
pm.to_csv(TABLES / "t4_pmedian_location_allocation.csv", index=False)

hubs = hubs_c.loc[list(best[K][1])].reset_index(drop=True)
hubs["hub_no"] = [f"RH{i+1}" for i in range(len(hubs))]
sel_ll = [hub_ll[i] for i in best[K][1]]
gss_u["hub"] = [hubs.hub_no[i] for i in D[:, list(best[K][1])].argmin(axis=1)]
cl_ll = [ll(g) for g in gcl_u.geometry]
Dc = road_km_matrix(cl_ll, sel_ll)
gcl_u["hub"] = [hubs.hub_no[i] for i in Dc.argmin(axis=1)]
gcl_u["road_km_to_hub"] = Dc.min(axis=1).round(1)
hubs["assigned_tpd"] = hubs.hub_no.map(gss_u.groupby("hub").site_waste_tpd.sum()).round(1)
hubs["design_capacity_tpd"] = (np.ceil(hubs.assigned_tpd * 1.25 / 10) * 10).astype(int)
kiln_ll = [ll(g) for g in kilns.geometry]
Dk = road_km_matrix(sel_ll, kiln_ll)
hubs["nearest_kiln"] = [kilns.site[i] for i in Dk.argmin(axis=1)]
hubs["kiln_road_km"] = Dk.min(axis=1).round(0)
hubs.drop(columns="geometry").to_csv(TABLES / "t5_proposed_recycling_hubs.csv", index=False)
gcl_u[["rank", "short", "waste_tpd", "hub", "road_km_to_hub"]].to_csv(TABLES / "t6_proximity_cluster_to_hub.csv", index=False)

facs = []
for _, h in hubs.iterrows():
    facs.append({"facility": f"{h.hub_no} Regional Textile Recycling Hub – {h.site}", "type": "Recycling hub",
                 "capacity_tpd": h.design_capacity_tpd, "geometry": h.geometry})
for _, c in gcl_u[gcl_u.top8].iterrows():
    facs.append({"facility": f"Segregation & baling unit – {c.short}", "type": "Segregation unit",
                 "capacity_tpd": int(math.ceil(c.waste_tpd * 1.2 / 5) * 5), "geometry": c.geometry})
for _, s_ in gss_u.iterrows():
    facs.append({"facility": f"Collection point – {s_.site}", "type": "Collection point",
                 "capacity_tpd": max(2, int(math.ceil(s_.site_waste_tpd))), "geometry": s_.geometry})
for _, k_ in kilns.iterrows():
    facs.append({"facility": k_.site, "type": "Co-processing kiln", "capacity_tpd": None, "geometry": k_.geometry})
gfacs = gpd.GeoDataFrame(facs, crs=UTM)
gfacs.to_crs(4326).to_file(PROC / "proposed_facilities.geojson", driver="GeoJSON")
gfacs.drop(columns="geometry").to_csv(TABLES / "t7_proposed_facility_network.csv", index=False)

# ============================================================== 7. routing


def tsp(Dm):
    m = len(Dm); tour, left = [0], set(range(1, m))
    while left:
        nxt = min(left, key=lambda j: Dm[tour[-1]][j]); tour.append(nxt); left.remove(nxt)
    tour.append(0); improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 2):
            for j in range(i + 1, len(tour) - 1):
                if Dm[tour[i-1]][tour[i]] + Dm[tour[j]][tour[j+1]] > Dm[tour[i-1]][tour[j]] + Dm[tour[i]][tour[j+1]] + 1e-6:
                    tour[i:j+1] = tour[i:j+1][::-1]; improved = True
    return tour


TRUCK_T, TRUNK_T = 10, 20
RESIDUE = 1 - 0.97   # S1 p.16: 97% of pre-consumer waste is recycled -> ~3% residue to co-processing
rows, geoms = [], []
hub_ll_map = dict(zip(hubs.hub_no, sel_ll))
for ci, c in gcl_u.iterrows():
    sites = gss_u[gss_u.cluster_id == c.cluster_id]
    depot = cl_ll[ci]
    if len(sites) > 1:
        pts = [depot] + [ll(g) for g in sites.geometry]
        Dm = road_km_matrix(pts, pts)
        tour = tsp(Dm.tolist())
        line, km = [], 0
        for a, b in zip(tour[:-1], tour[1:]):
            d_, _, cs = road_route(pts[a], pts[b]); km += d_; line += cs
        trips = math.ceil(c.waste_tpd / TRUCK_T)
        rows.append({"tier": "T1 milk-run", "route": f"{c.short}: {len(sites)} estates", "road_km_per_trip": round(km, 1),
                     "tpd": c.waste_tpd, "trips_per_day": trips, "vehicle_km_per_day": round(km * trips)})
        geoms.append({"tier": "T1", "label": c.short, "geometry": LineString(line)})
    d_, hrs, cs = road_route(depot, hub_ll_map[c.hub])
    if d_ > 1:
        trips = math.ceil(c.waste_tpd / TRUNK_T)
        rows.append({"tier": "T2 trunk", "route": f"{c.short} → {c.hub}", "road_km_per_trip": round(d_, 1), "drive_hours": round(hrs, 1),
                     "tpd": c.waste_tpd, "trips_per_day": trips, "vehicle_km_per_day": round(2 * d_ * trips), "tonne_km_per_day": round(d_ * c.waste_tpd)})
        geoms.append({"tier": "T2", "label": c.short, "geometry": LineString(cs)})
for _, h in hubs.iterrows():
    k_ = kilns[kilns.site == h.nearest_kiln].index[0]
    d_, hrs, cs = road_route(hub_ll_map[h.hub_no], kiln_ll[k_])
    t = round(h.assigned_tpd * RESIDUE, 1)
    rows.append({"tier": "T3 residue", "route": f"{h.hub_no} → {h.nearest_kiln}", "road_km_per_trip": round(d_, 1), "drive_hours": round(hrs, 1),
                 "tpd": t, "trips_per_day": math.ceil(t / TRUNK_T), "vehicle_km_per_day": round(2 * d_ * math.ceil(t / TRUNK_T)), "tonne_km_per_day": round(d_ * t)})
    geoms.append({"tier": "T3", "label": h.hub_no, "geometry": LineString(cs)})
rt = pd.DataFrame(rows)
rt.to_csv(TABLES / "t8_optimised_routes.csv", index=False)
groutes = gpd.GeoDataFrame(geoms, crs=4326).to_crs(UTM)
groutes.to_crs(4326).to_file(PROC / "optimised_routes.geojson", driver="GeoJSON")

# Baseline: status quo per S1 - pre-consumer waste routed to Panipat
pan = f"{PANIPAT[0]},{PANIPAT[1]}"
base_rows, base_geoms = [], []
for ci, c in gcl_u.iterrows():
    d_, hrs, cs = road_route(cl_ll[ci], pan)
    base_rows.append({"cluster": c.short, "tpd": c.waste_tpd, "road_km_to_panipat": round(d_), "drive_hours": round(hrs, 1),
                      "tonne_km_per_day": round(d_ * c.waste_tpd)})
    base_geoms.append({"label": c.short, "geometry": LineString(cs)})
base = pd.DataFrame(base_rows)
base.to_csv(TABLES / "t9_baseline_to_panipat.csv", index=False)
gbase = gpd.GeoDataFrame(base_geoms, crs=4326)
if not SLIDE:
    gbase.merge(base, left_on="label", right_on="cluster").drop(columns="label").to_file(PROC / "baseline_routes_panipat.geojson", driver="GeoJSON")

prop_tkm = rt.tonne_km_per_day.sum()
base_tkm = base.tonne_km_per_day.sum()
summary = {
    "gujarat_waste_tpd": round(guj_tpd), "gujarat_waste_ktpa": round(guj_kt, 1), "surat_tpd": surat_tpd,
    "surat_share_pct": round(surat_tpd / guj_tpd * 100, 1), "top8_share_pct": round(cl[cl.top8].waste_tpd.sum() / total * 100, 1),
    "hubs_k": K, "avg_haul_km_k": pm.loc[pm.k_hubs == K, "avg_haul_km"].item(), "avg_haul_km_k1": pm.loc[pm.k_hubs == 1, "avg_haul_km"].item(),
    "baseline_avg_km_to_panipat": round(base_tkm / base.tpd.sum()), "baseline_tonne_km_day": int(base_tkm),
    "proposed_tonne_km_day": int(prop_tkm), "tonne_km_reduction_pct": round((1 - prop_tkm / base_tkm) * 100, 1),
    "buffer25_pct": buf.loc[buf.buffer_km == 25, "pct_of_state_waste"].item(),
    "t1_trips_day": int(rt[rt.tier.str.startswith("T1")].trips_per_day.sum()), "t2_trips_day": int(rt[rt.tier.str.startswith("T2")].trips_per_day.sum()),
}
pd.Series(summary).to_csv(TABLES / "t0_summary.csv", header=["value"])

# ============================================================== 8. maps
SUB = gpd.GeoDataFrame(geometry=[STATE], crs=UTM)


def base_map(title, kicker, figsize=(11, 9.2), bounds=None):
    fig, ax = plt.subplots(figsize=figsize)
    dist_u.plot(ax=ax, color=LAND, edgecolor=EDGE, linewidth=0.6)
    SUB.boundary.plot(ax=ax, color="#5468A8", linewidth=1.2)
    ax.set_axis_off()
    if bounds is not None:
        ax.set_xlim(bounds[0], bounds[2]); ax.set_ylim(bounds[1], bounds[3])
    if not SLIDE:
        fig.text(0.03, 0.965, kicker.upper(), fontsize=10, family=MONO, color=GOLD, va="top")
        fig.text(0.03, 0.935, title, fontsize=26, family=SERIF, color=TEXT, va="top")
    x0, y0 = xmin + 20_000, ymin + 12_000
    for i in range(4):
        ax.add_patch(plt.Rectangle((x0 + i * 25_000, y0), 25_000, 5_000, fc=TEXT if i % 2 == 0 else BG, ec=TEXT, lw=0.6))
    ax.text(x0, y0 + 10_000, "0", fontsize=8, family=MONO, color=MUTED, ha="center")
    ax.text(x0 + 100_000, y0 + 10_000, "100 km", fontsize=8, family=MONO, color=MUTED, ha="center")
    ax.annotate("N", xy=(0.96, 0.97), xytext=(0.96, 0.89), xycoords="axes fraction", ha="center", fontsize=12,
                family=MONO, color=TEXT, arrowprops=dict(arrowstyle="-|>", color=TEXT, lw=1.4))
    fig.text(0.97, 0.02, "Sources: MoT 2026 · ASI 2022-23 (MoSPI) · OpenStreetMap/OSRM · Census boundaries  |  WGS84 / UTM 43N",
             fontsize=7.5, family=MONO, color=MUTED, ha="right")
    return fig, ax


def leg(ax, handles, title=None, loc="lower left", anchor=(0.0, 0.10)):
    lg = ax.legend(handles=handles, loc=loc, bbox_to_anchor=anchor, frameon=False, labelcolor=TEXT, title=title,
                   prop={"family": SANS, "size": 10}, labelspacing=1.1)
    if title:
        lg.get_title().set_color(GOLD); lg.get_title().set_family(MONO)


OFF_L = {"C01": (-70, -30), "C02": (28, -6), "C03": (0, 26), "C04": (-90, -6), "C05": (26, 6), "C06": (22, 14),
         "C07": (-62, -22), "C08": (22, 16), "C09": (24, 0), "C10": (26, -16), "C11": (-76, 10), "C12": (-20, 20),
         "C13": (14, -18), "C14": (16, 10), "C15": (22, -12)}


def labels(ax, gdf, only=None, size=9.5):
    for _, r in gdf.iterrows():
        if only is not None and not only(r):
            continue
        dx, dy = OFF_L.get(r.cluster_id, (14, 10))
        ax.annotate(f"{r['rank']:02d}  {r.short}" if r.top8 else r.short, (r.geometry.x, r.geometry.y), xytext=(dx, dy),
                    textcoords="offset points", fontsize=size, family=SANS, fontweight="bold" if r.top8 else "normal",
                    color=TEXT, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6),
                    bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=EDGE, lw=0.6, alpha=0.9))


def save(fig, name):
    fig.savefig(MAPS / name, dpi=200, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


area = lambda t: np.clip(np.sqrt(t) * 55, 25, 2400)

# M1
fig, ax = base_map("Where fabric waste is generated", "Map 01 · 15 clusters · 41 industrial estates")
gss_u.plot(ax=ax, markersize=10, color=MINT, alpha=0.8, zorder=3)
gcl_u.plot(ax=ax, markersize=area(gcl_u.waste_tpd), color=HOT, alpha=0.55, edgecolor=TEXT, lw=0.6, zorder=4)
labels(ax, gcl_u)
leg(ax, [Line2D([], [], marker="o", ls="", color=HOT, alpha=.6, ms=math.sqrt(area(v)) / 1.7, label=f"{v} t/day") for v in (10, 50, 762)]
    + [Line2D([], [], marker="o", ls="", color=MINT, ms=5, label="Industrial estate")], "WASTE GENERATED")
save(fig, "m01_waste_generating_locations.png")

# M2 KDE
heat = LinearSegmentedColormap.from_list("vat", [LAND, "#3B2B6B", "#8E2C6E", HOT, GOLD, "#FFF3C4"])
fig, ax = base_map("Density of fabric waste", "Map 02 · Kernel density · 20 km bandwidth")
lv = np.nanpercentile(dens_m, 99.9)
im = ax.imshow(np.ma.masked_invalid(dens_m), extent=(xmin, xmin + gx.shape[1] * res, ymin, ymin + gx.shape[0] * res),
               origin="lower", cmap=heat, zorder=2, norm=matplotlib.colors.PowerNorm(0.45, vmin=0, vmax=lv))
dist_u.boundary.plot(ax=ax, color=EDGE, lw=0.4, zorder=3)
cax = fig.add_axes([0.80, 0.30, 0.015, 0.30]); cb = fig.colorbar(im, cax=cax)
cb.set_label("t/day per km²", color=MUTED, family=MONO); cb.outline.set_edgecolor(EDGE)
labels(ax, gcl_u, only=lambda r: r.top8)
save(fig, "m02_kernel_density_hotspots.png")

# M3 Gi*
gcol = {"Hot spot 99%": HOT, "Hot spot 95%": "#D9573A", "Hot spot 90%": "#8E3B4F", "Not significant": LAND, "Cold spot": "#2B6CB0"}
fig, ax = base_map("Statistically significant hot spots", "Map 03 · Getis-Ord Gi* · district totals")
for k_, c_ in gcol.items():
    sub = dist_u[dist_u.gi_class == k_]
    if len(sub):
        sub.plot(ax=ax, color=c_, edgecolor=EDGE, lw=0.6, zorder=2)
SUB.boundary.plot(ax=ax, color="#5468A8", lw=1.2, zorder=3)
for _, r in dist_u.iterrows():
    if r.gi_class != "Not significant" or r.waste_tpd > 25:
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, f"{r.district}\nz = {r.GiZ}", fontsize=8, family=MONO, ha="center", color=TEXT, zorder=4)
leg(ax, [Patch(fc=c_, ec=EDGE, label=k_) for k_, c_ in gcol.items()], "GI* CLASS")
save(fig, "m03_getis_ord_district_hotspots.png")

# M4 top-8
fig, ax = base_map("The eight biggest contributors", "Map 04 · Ranked by waste generated (t/day)")
gcl_u[~gcl_u.top8].plot(ax=ax, markersize=30, color=MUTED, zorder=3)
for t_, c_ in (("Critical", HOT), ("High", GOLD)):
    s_ = gcl_u[gcl_u.tier == t_]
    s_.plot(ax=ax, markersize=np.clip(s_.FWHI * 9, 120, 900), color=c_, edgecolor=TEXT, lw=0.8, zorder=4)
for _, r in gcl_u[gcl_u.top8].iterrows():
    ax.text(r.geometry.x, r.geometry.y, str(r["rank"]), ha="center", va="center", fontsize=9, family=MONO,
            fontweight="bold", color=BG, zorder=5)
labels(ax, gcl_u, only=lambda r: r.top8)
leg(ax, [Line2D([], [], marker="o", ls="", color=HOT, ms=15, label="Critical (≥100 t/day)"),
         Line2D([], [], marker="o", ls="", color=GOLD, ms=11, label="High (ranks 2–8)"),
         Line2D([], [], marker="o", ls="", color=MUTED, ms=6, label="Moderate")], "TIER")
save(fig, "m04_top8_major_contributors.png")

# M5 buffers
fig, ax = base_map("How far the waste sits from the hotspots", "Map 05 · 10 / 25 / 50 km buffers")
for r, c_, a in ((50_000, "#3B2B6B", .7), (25_000, "#8E2C6E", .7), (10_000, HOT, .75)):
    gpd.GeoSeries([top_u.buffer(r).union_all()], crs=UTM).intersection(STATE).plot(ax=ax, color=c_, alpha=a, zorder=2, edgecolor="none")
gss_u.plot(ax=ax, markersize=8, color=TEXT, zorder=4)
labels(ax, gcl_u, only=lambda r: r.top8)
leg(ax, [Patch(fc=c_, label=f"{k} km  →  {p}% of waste") for c_, k, p in zip([HOT, "#8E2C6E", "#3B2B6B"], buf.buffer_km, buf.pct_of_state_waste)], "BUFFER")
save(fig, "m05_buffer_proximity_analysis.png")

# M6 facilities
fig, ax = base_map("A network to catch the waste", f"Map 06 · {K} hubs · 8 segregation units · 41 collection points")
gfacs[gfacs["type"] == "Collection point"].plot(ax=ax, markersize=14, color=MINT, zorder=3)
gfacs[gfacs["type"] == "Segregation unit"].plot(ax=ax, marker="s", markersize=80, color=GOLD, edgecolor=BG, lw=0.8, zorder=4)
kilns.plot(ax=ax, marker="^", markersize=130, color=MUTED, edgecolor=BG, zorder=4)
hubs.plot(ax=ax, marker="*", markersize=700, color=HOT, edgecolor=TEXT, lw=0.8, zorder=5)
for i, h in hubs.iterrows():
    ax.annotate(f"{h.hub_no}  {h.site.split(' (')[0]}\n{h.design_capacity_tpd} t/day", (h.geometry.x, h.geometry.y),
                xytext=(18, -8 + (i % 2) * 22 - 11), textcoords="offset points", fontsize=8.5, family=SANS, fontweight="bold", color=TEXT,
                bbox=dict(boxstyle="round,pad=0.3", fc=BG, ec=HOT, lw=0.8))
for _, k_ in kilns.iterrows():
    ax.annotate(k_.site.split(" - ")[0], (k_.geometry.x, k_.geometry.y), xytext=(8, -14), textcoords="offset points",
                fontsize=7.5, family=MONO, color=MUTED)
leg(ax, [Line2D([], [], marker="*", ls="", color=HOT, ms=18, label="Regional recycling hub"),
         Line2D([], [], marker="s", ls="", color=GOLD, ms=9, label="Segregation & baling unit"),
         Line2D([], [], marker="o", ls="", color=MINT, ms=6, label="Collection point"),
         Line2D([], [], marker="^", ls="", color=MUTED, ms=10, label="Cement-kiln co-processing")], "FACILITY")
save(fig, "m06_proposed_facilities.png")

# M7 routes
rs = {"T1": (MINT, 1.3, "-", "Tier 1 · milk-run collection"), "T2": (GOLD, 2.2, "-", "Tier 2 · trunk to hub"),
      "T3": (ROSE, 1.5, (0, (4, 2)), "Tier 3 · residue to kiln")}
fig, ax = base_map("Optimised routes on real roads", "Map 07 · OSRM / OpenStreetMap network")
for t_, (c_, lw, ls, _) in rs.items():
    groutes[groutes.tier == t_].plot(ax=ax, color=c_, linewidth=lw, linestyle=ls, zorder=3)
gss_u.plot(ax=ax, markersize=8, color=MINT, zorder=4)
gcl_u.plot(ax=ax, marker="s", markersize=28, color=GOLD, edgecolor=BG, lw=.5, zorder=4)
hubs.plot(ax=ax, marker="*", markersize=520, color=HOT, edgecolor=TEXT, zorder=5)
kilns.plot(ax=ax, marker="^", markersize=100, color=MUTED, edgecolor=BG, zorder=5)
for _, h in hubs.iterrows():
    ax.annotate(h.hub_no, (h.geometry.x, h.geometry.y), xytext=(10, 8), textcoords="offset points", fontsize=10, family=MONO, color=HOT, fontweight="bold")
leg(ax, [Line2D([], [], color=c_, lw=lw, ls=ls, label=l) for c_, lw, ls, l in rs.values()]
    + [Line2D([], [], marker="*", ls="", color=HOT, ms=14, label="Recycling hub")], "ROUTE")
save(fig, "m07_optimised_routes.png")

# M8 baseline vs proposed (India extent)
india = gpd.read_file(RAW / "india_states_simplified.geojson").to_crs(4326)
guj = gpd.read_file(RAW / "gujarat_districts.geojson").to_crs(4326)
fig, ax = plt.subplots(figsize=(9, 9.2))
india.plot(ax=ax, color="#111A3A", edgecolor=EDGE, lw=0.6)
guj.plot(ax=ax, color=LAND, edgecolor=EDGE, lw=0.4)
for nm, (x_, y_) in {"RAJASTHAN": (73.2, 26.6), "MADHYA PRADESH": (77.0, 23.4), "HARYANA": (76.0, 29.6), "GUJARAT": (71.2, 22.9), "MAHARASHTRA": (75.5, 20.4)}.items():
    ax.text(x_, y_, nm, fontsize=8, family=MONO, color=MUTED, ha="center", alpha=0.8)
gbase.plot(ax=ax, color=HOT, lw=1.0, alpha=0.75)
ax.scatter(*PANIPAT, s=260, marker="*", color=GOLD, edgecolor=TEXT, zorder=5)
ax.annotate("Panipat\nrecycling hub", PANIPAT, xytext=(8, -4), textcoords="offset points", fontsize=10, family=SANS, color=TEXT, fontweight="bold")
gcl.plot(ax=ax, markersize=area(gcl.waste_tpd) / 3, color=HOT, edgecolor=TEXT, lw=.5, zorder=4)
ax.set_xlim(67.8, 78.5); ax.set_ylim(19.8, 31.9); ax.set_axis_off()
if not SLIDE:
    fig.text(0.03, 0.965, "MAP 08 · STATUS QUO", fontsize=10, family=MONO, color=GOLD, va="top")
    fig.text(0.03, 0.935, "Today: waste travels to Panipat", fontsize=26, family=SERIF, color=TEXT, va="top")
    fig.text(0.03, 0.885, f"Avg {summary['baseline_avg_km_to_panipat']} road-km per tonne (MoT 2026: most pre-consumer waste is routed to Panipat)",
             fontsize=10, family=SANS, color=MUTED, va="top")
fig.text(0.97, 0.02, "Sources: MoT 2026 · OpenStreetMap/OSRM · GADM state outlines (geohacker/india)", fontsize=7.5, family=MONO, color=MUTED, ha="right")
save(fig, "m08_baseline_to_panipat.png")

# ============================================================== charts (report figures)


def chart_frame(ax):
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(labelsize=9)


c = cl.sort_values("waste_tpd")
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(c.short, c.waste_tpd, color=[HOT if i == "C01" else GOLD if t else MUTED for i, t in zip(c.cluster_id, c.top8)])
for y, v in enumerate(c.waste_tpd):
    ax.text(v + 8, y, f"{v:,.0f}", va="center", fontsize=9, family=MONO, color=TEXT)
ax.set_xscale("symlog", linthresh=20); ax.set_xlabel("t/day (log scale)", family=MONO); chart_frame(ax)
fig.text(0.02, 0.96, "Surat alone is 82% of Gujarat's fabric waste", family=SERIF, fontsize=20, color=TEXT)
fig.savefig(CHARTS / "c01_waste_by_cluster.png", dpi=200, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(pm.k_hubs, pm.avg_haul_km, marker="o", color=GOLD, lw=2)
ax.scatter([K], pm.loc[pm.k_hubs == K, "avg_haul_km"], s=200, color=HOT, zorder=5)
for k_, v in zip(pm.k_hubs, pm.avg_haul_km):
    ax.text(k_, v + 1.5, f"{v}", ha="center", fontsize=9, family=MONO)
ax.set_xlabel("Hubs (k)", family=MONO); ax.set_ylabel("Avg road-km per tonne", family=MONO); chart_frame(ax)
fig.savefig(CHARTS / "c02_pmedian_elbow.png", dpi=200, bbox_inches="tight"); plt.close(fig)

print(json.dumps(summary, indent=1, default=float))
print(base_summary.to_string(index=False))
print(cl[["rank", "short", "waste_tpd", "share_pct", "FWHI", "tier"]].to_string(index=False))
print(buf.to_string(index=False)); print(pm.to_string(index=False))
print(hubs[["hub_no", "site", "assigned_tpd", "design_capacity_tpd", "nearest_kiln", "kiln_road_km"]].to_string(index=False))
print(rt.to_string(index=False)); print(base.to_string(index=False))
print(dist_u[["district", "waste_tpd", "GiZ", "gi_class"]].sort_values("GiZ", ascending=False).head(8).to_string(index=False))
