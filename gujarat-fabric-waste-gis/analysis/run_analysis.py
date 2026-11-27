"""
GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning - Gujarat
-----------------------------------------------------------------------------------------
End-to-end analysis pipeline (Python/GeoPandas mirror of the QGIS workflow in docs/qgis_workflow.md).

Steps
  1. Waste generation estimate per cluster (activity-based emission factors)
  2. Composite Fabric Waste Hotspot Index (FWHI) + Top-8 ranking
  3. Kernel density (heat-map) of waste generation
  4. District-level Getis-Ord Gi* hot-spot statistic
  5. Buffer (10/25/50 km) + proximity analysis
  6. Facility siting: p-median location-allocation over candidate hubs
  7. Optimal collection routes (nearest-neighbour + 2-opt) and trunk routes
  8. Thematic maps + charts + tables  -> outputs/

Run:  python analysis/run_analysis.py      (from the project root)

NOTE: production volumes in data/raw/textile_clusters.csv are planning-level
indicative estimates compiled for this proposal. Replace with GPCB / DIC / MSME
Udyam / Textile Commissioner figures in the final phase - every output regenerates.
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import LineString, Point

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC = ROOT / "data/raw", ROOT / "data/processed"
MAPS, TABLES, CHARTS = ROOT / "outputs/maps", ROOT / "outputs/tables", ROOT / "outputs/charts"
for d in (PROC, MAPS, TABLES, CHARTS):
    d.mkdir(parents=True, exist_ok=True)

UTM = "EPSG:32643"  # WGS84 / UTM 43N - metric CRS for distance work
CIRCUITY = 1.30     # road distance ~= 1.30 x straight-line (Indian highway network average)
WORKING_DAYS = 300

# Palette (indigo = denim/textile, madder red = waste/heat, saffron, teal = solutions)
INDIGO, MADDER, SAFFRON, TEAL, INK, MUTED, LAND = (
    "#1F2A44", "#D1495B", "#EDA93B", "#00798C", "#1B1B1B", "#6B7280", "#F3F4F6")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.edgecolor": "#9CA3AF", "axes.titleweight": "bold"})

# --------------------------------------------------------------------------- 1
# Activity-based waste factors (fraction of throughput becoming fabric/fibre waste)
WASTE_FACTOR = {"spinning_tpd": 0.06,    # soft/hard waste, comber noil, sweepings
                "weaving_tpd": 0.02,     # selvedge, yarn waste, fents
                "processing_tpd": 0.035, # fents, misprints, rejects, shrinkage cut-offs
                "garment_tpd": 0.15}     # cutting-room waste (pre-consumer)
ACT = list(WASTE_FACTOR)

cl = pd.read_csv(RAW / "textile_clusters.csv")
for a, f in WASTE_FACTOR.items():
    cl[a.replace("_tpd", "_waste_tpd")] = cl[a] * f
wcols = [a.replace("_tpd", "_waste_tpd") for a in ACT]
cl["waste_tpd"] = cl[wcols].sum(axis=1).round(2)
cl["waste_tpa"] = (cl["waste_tpd"] * WORKING_DAYS).round(0)
cl["recycling_gap"] = (1 - cl["existing_recycling_capacity_tpd"] / cl["waste_tpd"]).clip(0, 1)
cl["hard_to_recycle_share"] = ((cl["processing_waste_tpd"] + cl["garment_waste_tpd"] * 0.5)
                               / cl["waste_tpd"]).fillna(0)

# --------------------------------------------------------------------------- 2
def minmax(s):
    return (s - s.min()) / (s.max() - s.min())

W = {"waste": 0.60, "units": 0.15, "hard": 0.15, "gap": 0.10}
cl["FWHI"] = (W["waste"] * minmax(cl["waste_tpd"]) + W["units"] * minmax(np.log10(cl["approx_units"]))
              + W["hard"] * minmax(cl["hard_to_recycle_share"]) + W["gap"] * minmax(cl["recycling_gap"]))
cl["FWHI"] = (cl["FWHI"] * 100).round(1)
cl = cl.sort_values("FWHI", ascending=False).reset_index(drop=True)
cl["rank"] = np.arange(1, len(cl) + 1)
cl["short"] = cl["cluster"].str.split(" ").str[0].str.replace("-", "–")
cl.loc[cl.cluster_id == "C04", "short"] = "Vapi–Valsad"
cl.loc[cl.cluster_id == "C05", "short"] = "Bharuch–Ankleshwar"
cl.loc[cl.cluster_id == "C08", "short"] = "Kalol–Gandhinagar"
TOP_N = 8
cl["top8"] = cl["rank"] <= TOP_N
cl["tier"] = np.select([cl["rank"] <= 2, cl["rank"] <= TOP_N], ["Critical", "High"], "Moderate")
total_waste = cl["waste_tpd"].sum()
cl["share_pct"] = (cl["waste_tpd"] / total_waste * 100).round(1)

gcl = gpd.GeoDataFrame(cl, geometry=gpd.points_from_xy(cl.lon, cl.lat), crs=4326)
gcl.to_file(PROC / "clusters_ranked.geojson", driver="GeoJSON")
cl[["rank", "cluster_id", "cluster", "district", "dominant_activity", "approx_units"] + wcols
   + ["waste_tpd", "waste_tpa", "share_pct", "FWHI", "tier"]].to_csv(TABLES / "t1_cluster_ranking.csv", index=False)

# Sub-sites (industrial estates) carry the waste mass for density / routing
ss = pd.read_csv(RAW / "sub_sites.csv").merge(cl[["cluster_id", "waste_tpd", "short", "rank"]], on="cluster_id")
ss["site_waste_tpd"] = (ss["share"] * ss["waste_tpd"]).round(2)
gss = gpd.GeoDataFrame(ss, geometry=gpd.points_from_xy(ss.lon, ss.lat), crs=4326)
gss.to_file(PROC / "waste_generator_sites.geojson", driver="GeoJSON")

dist = gpd.read_file(RAW / "gujarat_districts.geojson")[["district", "geometry"]]
dist["geometry"] = dist.geometry.make_valid()
dist_u = dist.to_crs(UTM)
dist_u["geometry"] = dist_u.geometry.make_valid().buffer(0)
state_u = dist_u.dissolve()
gss_u, gcl_u = gss.to_crs(UTM), gcl.to_crs(UTM)

# --------------------------------------------------------------------------- 3  KDE
xmin, ymin, xmax, ymax = state_u.total_bounds
res = 3000
gx, gy = np.meshgrid(np.arange(xmin, xmax, res), np.arange(ymin, ymax, res))
bw = 25_000
dens = np.zeros_like(gx, dtype=float)
for p, w in zip(gss_u.geometry, gss_u.site_waste_tpd):
    d2 = (gx - p.x) ** 2 + (gy - p.y) ** 2
    dens += w * np.exp(-d2 / (2 * bw ** 2))
dens /= (2 * math.pi * bw ** 2) / 1e6  # tonnes/day per km^2
# mask outside Gujarat
from shapely import contains_xy  # noqa: E402
inside = contains_xy(state_u.geometry.iloc[0], gx.ravel(), gy.ravel()).reshape(gx.shape)
dens_m = np.where(inside, dens, np.nan)

# --------------------------------------------------------------------------- 4  Gi*
dw = gpd.sjoin(gcl_u[["waste_tpd", "geometry"]], dist_u, predicate="within").groupby("district")["waste_tpd"].sum()
dist_u["waste_tpd"] = dist_u["district"].map(dw).fillna(0)
x = dist_u["waste_tpd"].values
n = len(x)
geoms = dist_u.geometry.buffer(500).values
Wm = np.array([[1.0 if (i == j or geoms[i].intersects(geoms[j])) else 0.0 for j in range(n)] for i in range(n)])
xbar, s = x.mean(), math.sqrt((x ** 2).mean() - x.mean() ** 2)
gi = []
for i in range(n):
    wi = Wm[i]
    num = (wi * x).sum() - xbar * wi.sum()
    den = s * math.sqrt((n * (wi ** 2).sum() - wi.sum() ** 2) / (n - 1))
    gi.append(num / den)
dist_u["GiZ"] = np.round(gi, 2)
dist_u["gi_class"] = pd.cut(dist_u["GiZ"], [-99, -1.65, 1.65, 1.96, 2.58, 99],
                            labels=["Cold spot", "Not significant", "Hot spot 90%", "Hot spot 95%", "Hot spot 99%"])
dist_u.drop(columns="geometry").sort_values("GiZ", ascending=False).to_csv(TABLES / "t2_district_getis_ord.csv", index=False)
dist_u.to_crs(4326).to_file(PROC / "districts_gi.geojson", driver="GeoJSON")

# --------------------------------------------------------------------------- 5  buffers / proximity
top_u = gcl_u[gcl_u.top8]
buf_rows = []
for r in (10_000, 25_000, 50_000):
    zone = top_u.buffer(r).union_all()
    cov = gss_u[gss_u.within(zone)]["site_waste_tpd"].sum()
    buf_rows.append({"buffer_km": r // 1000, "area_km2": round(zone.intersection(state_u.geometry.iloc[0]).area / 1e6),
                     "waste_captured_tpd": round(cov, 1), "pct_of_state_waste": round(cov / total_waste * 100, 1)})
buf_df = pd.DataFrame(buf_rows)
buf_df.to_csv(TABLES / "t3_buffer_analysis.csv", index=False)

# --------------------------------------------------------------------------- 6  p-median
fac = pd.read_csv(RAW / "candidate_facilities.csv")
gfac = gpd.GeoDataFrame(fac, geometry=gpd.points_from_xy(fac.lon, fac.lat), crs=4326).to_crs(UTM)
hubs_c = gfac[gfac["type"] == "candidate_hub"].reset_index(drop=True)
kilns = gfac[gfac["type"] == "co_processing"].reset_index(drop=True)
D = np.array([[p.distance(h) / 1000 * CIRCUITY for h in hubs_c.geometry] for p in gss_u.geometry])  # km
wv = gss_u["site_waste_tpd"].values
pm_rows, best = [], {}
for k in range(1, 7):
    cbest = None
    for combo in itertools.combinations(range(len(hubs_c)), k):
        cost = (wv * D[:, combo].min(axis=1)).sum()
        if cbest is None or cost < cbest[0]:
            cbest = (cost, combo)
    best[k] = cbest
    pm_rows.append({"k_hubs": k, "tonne_km_per_day": round(cbest[0]),
                    "avg_haul_km": round(cbest[0] / wv.sum(), 1),
                    "hubs": "; ".join(hubs_c.loc[list(cbest[1]), "site"])})
pm = pd.DataFrame(pm_rows)
pm.to_csv(TABLES / "t4_pmedian_location_allocation.csv", index=False)
K = 4  # elbow of the cost curve (see chart c03)
sel = list(best[K][1])
hubs = hubs_c.loc[sel].reset_index(drop=True)
hubs["hub_no"] = [f"RH{i+1}" for i in range(len(hubs))]
Dc = np.array([[p.distance(h) / 1000 * CIRCUITY for h in hubs.geometry] for p in gcl_u.geometry])
gcl_u["hub"] = [hubs.hub_no[i] for i in Dc.argmin(axis=1)]
gcl_u["dist_to_hub_km"] = Dc.min(axis=1).round(1)
hub_load = gcl_u.groupby("hub")["waste_tpd"].sum()
hubs["assigned_tpd"] = hubs.hub_no.map(hub_load).round(1)
hubs["design_capacity_tpd"] = (np.ceil(hubs["assigned_tpd"] * 1.25 / 10) * 10).astype(int)  # 25% headroom
Dk = np.array([[h.distance(k_) / 1000 * CIRCUITY for k_ in kilns.geometry] for h in hubs.geometry])
hubs["nearest_kiln"] = [kilns.site[i] for i in Dk.argmin(axis=1)]
hubs["kiln_km"] = Dk.min(axis=1).round(0)
hubs.drop(columns="geometry").to_csv(TABLES / "t5_proposed_recycling_hubs.csv", index=False)
gcl_u[["rank", "cluster", "waste_tpd", "hub", "dist_to_hub_km"]].to_csv(TABLES / "t6_proximity_cluster_to_hub.csv", index=False)

# Proposed facility network (one entry per facility type)
facs = []
for _, h in hubs.iterrows():
    facs.append({"facility": f"{h.hub_no} Regional Textile Recycling Hub - {h.site}", "type": "Recycling hub (mechanical + sorting)",
                 "capacity_tpd": h.design_capacity_tpd, "geometry": h.geometry})
for _, c in gcl_u.iterrows():
    if c.top8:
        facs.append({"facility": f"Segregation & baling unit - {c.short}", "type": "Segregation unit",
                     "capacity_tpd": int(math.ceil(c.waste_tpd * 1.2 / 5) * 5), "geometry": c.geometry})
for _, s_ in gss_u.iterrows():
    facs.append({"facility": f"Fabric collection point - {s_.site}", "type": "Collection point",
                 "capacity_tpd": max(2, int(math.ceil(s_.site_waste_tpd))), "geometry": s_.geometry})
for _, k_ in kilns.iterrows():
    facs.append({"facility": k_.site, "type": "Co-processing (cement kiln RDF)", "capacity_tpd": None, "geometry": k_.geometry})
gfacs = gpd.GeoDataFrame(facs, crs=UTM)
gfacs.to_crs(4326).to_file(PROC / "proposed_facilities.geojson", driver="GeoJSON")
gfacs.drop(columns="geometry").to_csv(TABLES / "t7_proposed_facility_network.csv", index=False)

# --------------------------------------------------------------------------- 7  routing
def tsp_route(depot, pts):
    """Nearest-neighbour tour from depot, improved by 2-opt; returns ordered index list."""
    nodes = [depot] + pts
    m = len(nodes)
    Dm = np.array([[nodes[i].distance(nodes[j]) for j in range(m)] for i in range(m)])
    tour, left = [0], set(range(1, m))
    while left:
        nxt = min(left, key=lambda j: Dm[tour[-1], j]); tour.append(nxt); left.remove(nxt)
    tour.append(0)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 2):
            for j in range(i + 1, len(tour) - 1):
                if Dm[tour[i-1], tour[i]] + Dm[tour[j], tour[j+1]] > Dm[tour[i-1], tour[j]] + Dm[tour[i], tour[j+1]] + 1e-6:
                    tour[i:j+1] = tour[i:j+1][::-1]; improved = True
    length = sum(Dm[tour[i], tour[i+1]] for i in range(len(tour) - 1))
    return tour, nodes, length / 1000 * CIRCUITY

TRUCK_T = 10   # t per collection truck trip (baled)
TRUNK_T = 20   # t per trunk trailer
route_rows, route_geoms = [], []
for _, c in gcl_u.iterrows():
    sites = gss_u[gss_u.cluster_id == c.cluster_id]
    if len(sites) > 1:  # Tier 1: milk-run inside cluster, depot = segregation unit (cluster centroid)
        tour, nodes, km = tsp_route(c.geometry, list(sites.geometry))
        route_geoms.append({"tier": "Tier 1 - collection milk-run", "cluster": c.short,
                            "geometry": LineString([nodes[i] for i in tour])})
        route_rows.append({"tier": "T1 collection", "route": f"{c.short} milk-run ({len(sites)} estates)",
                           "km_per_trip": round(km, 1), "tpd": c.waste_tpd, "trips_per_day": math.ceil(c.waste_tpd / TRUCK_T)})
    h = hubs[hubs.hub_no == c.hub].iloc[0]
    if c.dist_to_hub_km > 1:  # Tier 2: trunk to regional hub
        route_geoms.append({"tier": "Tier 2 - trunk to hub", "cluster": c.short,
                            "geometry": LineString([c.geometry, h.geometry])})
        route_rows.append({"tier": "T2 trunk", "route": f"{c.short} -> {h.hub_no} {h.site}",
                           "km_per_trip": c.dist_to_hub_km, "tpd": c.waste_tpd,
                           "trips_per_day": math.ceil(c.waste_tpd / TRUNK_T)})
for _, h in hubs.iterrows():  # Tier 3: residual (~15%) to cement kiln
    k_ = kilns[kilns.site == h.nearest_kiln].iloc[0]
    route_geoms.append({"tier": "Tier 3 - residue to co-processing", "cluster": h.hub_no,
                        "geometry": LineString([h.geometry, k_.geometry])})
    route_rows.append({"tier": "T3 residue", "route": f"{h.hub_no} -> {h.nearest_kiln}", "km_per_trip": h.kiln_km,
                       "tpd": round(h.assigned_tpd * 0.15, 1), "trips_per_week": math.ceil(h.assigned_tpd * 0.15 * 6 / TRUNK_T)})
rt = pd.DataFrame(route_rows)
rt["vehicle_km_per_day"] = (rt["km_per_trip"] * rt["trips_per_day"].fillna(rt["trips_per_week"] / 6)).round(0)
rt.to_csv(TABLES / "t8_optimised_routes.csv", index=False)
groutes = gpd.GeoDataFrame(route_geoms, crs=UTM)
groutes.to_crs(4326).to_file(PROC / "optimised_routes.geojson", driver="GeoJSON")

summary = {
    "total_waste_tpd": round(total_waste, 1), "total_waste_tpa": round(total_waste * WORKING_DAYS),
    "top8_share_pct": round(cl[cl.top8].waste_tpd.sum() / total_waste * 100, 1),
    "top2_share_pct": round(cl.head(2).waste_tpd.sum() / total_waste * 100, 1),
    "hubs": K, "avg_haul_km_k4": pm.loc[pm.k_hubs == K, "avg_haul_km"].item(),
    "avg_haul_km_k1": pm.loc[pm.k_hubs == 1, "avg_haul_km"].item(),
}
pd.Series(summary).to_csv(TABLES / "t0_summary.csv", header=["value"])

# =========================================================================== MAPS
dist_w = dist_u  # utm
lab_off = {"C01": (-60, -25), "C02": (25, -10), "C03": (0, 30), "C04": (-75, -10), "C05": (25, 5), "C06": (20, 15),
           "C07": (-55, -25), "C08": (20, 18), "C09": (25, 0), "C10": (25, -18), "C11": (-70, 10), "C12": (-10, 20),
           "C13": (15, -18), "C14": (15, 10), "C15": (20, -12)}


def base(ax, title, sub=None, fill=LAND):
    dist_w.plot(ax=ax, color=fill, edgecolor="#C7CBD1", linewidth=0.5)
    state_u.boundary.plot(ax=ax, color="#6B7280", linewidth=1.0)
    ax.set_axis_off()
    ax.set_title(title, loc="left", fontsize=15, color=INK, pad=12)
    if sub:
        ax.text(0, 1.0, sub, transform=ax.transAxes, fontsize=9.5, color=MUTED, va="bottom")
    # north arrow + scale bar
    ax.annotate("N", xy=(0.95, 0.95), xytext=(0.95, 0.87), xycoords="axes fraction", ha="center",
                fontsize=12, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5))
    x0, y0 = xmin + 20_000, ymin + 15_000
    for i, c in enumerate([INK, "white", INK, "white"]):
        ax.add_patch(plt.Rectangle((x0 + i * 25_000, y0), 25_000, 6_000, fc=c, ec=INK, lw=0.6))
    ax.text(x0, y0 + 10_000, "0", fontsize=7, ha="center")
    ax.text(x0 + 100_000, y0 + 10_000, "100 km", fontsize=7, ha="center")
    ax.text(1, -0.01, "CRS: WGS84 / UTM 43N  |  Data: indicative cluster estimates (planning stage)",
            transform=ax.transAxes, fontsize=7, color=MUTED, ha="right", va="top")


def label(ax, gdf, size=8, only=None, bold_top=True):
    for _, r in gdf.iterrows():
        if only is not None and not only(r):
            continue
        dx, dy = lab_off.get(r.cluster_id, (15, 10))
        ax.annotate(f"{r['rank']}. {r.short}" if r.top8 else r.short, (r.geometry.x, r.geometry.y),
                    xytext=(dx, dy), textcoords="offset points", fontsize=size,
                    fontweight="bold" if (r.top8 and bold_top) else "normal", color=INK,
                    arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.6),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))


def save(fig, name):
    fig.savefig(MAPS / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# M1 study area & all generating locations
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 1 · Textile & fabric waste generating locations, Gujarat",
     "All 15 textile clusters and 41 industrial estates; bubble size = estimated fabric waste (t/day)")
gss_u.plot(ax=ax, markersize=8, color=INDIGO, alpha=0.6, zorder=3)
gcl_u.plot(ax=ax, markersize=gcl_u.waste_tpd * 9, color=MADDER, alpha=0.55, edgecolor="white", lw=0.8, zorder=4)
label(ax, gcl_u)
h = [Line2D([], [], marker="o", ls="", color=MADDER, alpha=.6, ms=m, label=f"{v} t/day") for v, m in ((10, 6), (50, 13), (150, 22))]
h += [Line2D([], [], marker="o", ls="", color=INDIGO, ms=4, label="Industrial estate / sub-site")]
ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 0.11), frameon=False, title="Waste generation", labelspacing=1.4, borderpad=1.2)
save(fig, "m01_waste_generating_locations.png")

# M2 KDE density
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
heat = LinearSegmentedColormap.from_list("heat", ["#FFF7EC", "#FDD49E", "#FC8D59", "#D7301F", "#7F0000"])
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 2 · Fabric waste density (Kernel Density Estimation)",
     "Gaussian kernel, 25 km bandwidth, weighted by estate-level waste; 3 km grid")
im = ax.imshow(np.ma.masked_invalid(dens_m), extent=(xmin, xmin + gx.shape[1] * res, ymin, ymin + gx.shape[0] * res),
               origin="lower", cmap=heat, zorder=2, alpha=0.9, vmin=0, vmax=np.nanpercentile(dens_m, 99.8))
dist_w.boundary.plot(ax=ax, color="#9CA3AF", lw=0.4, zorder=3)
cb = fig.colorbar(im, ax=ax, shrink=0.45, pad=0.01); cb.set_label("t/day per km²")
label(ax, gcl_u, only=lambda r: r.top8)
save(fig, "m02_kernel_density_hotspots.png")

# M3 Gi*
gi_col = {"Hot spot 99%": "#B2182B", "Hot spot 95%": "#EF8A62", "Hot spot 90%": "#FDDBC7",
          "Not significant": "#F3F4F6", "Cold spot": "#67A9CF"}
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 3 · District hot-spot analysis (Getis-Ord Gi*)",
     "Queen contiguity; district fabric waste totals; z-score significance classes")
for cls_, col in gi_col.items():
    sub = dist_w[dist_w.gi_class == cls_]
    if len(sub):
        sub.plot(ax=ax, color=col, edgecolor="white", lw=0.6, zorder=2)
state_u.boundary.plot(ax=ax, color="#6B7280", lw=1, zorder=3)
for _, r in dist_w.iterrows():
    if r.gi_class != "Not significant" or r.waste_tpd > 20:
        c_ = r.geometry.representative_point()
        ax.text(c_.x, c_.y, f"{r.district}\nz={r.GiZ}", fontsize=7, ha="center", color=INK, zorder=4)
ax.legend(handles=[Patch(fc=c, ec="#9CA3AF", label=l) for l, c in gi_col.items()], loc="lower left", bbox_to_anchor=(0.0, 0.11),
          frameon=False, title="Gi* class")
save(fig, "m03_getis_ord_district_hotspots.png")

# M4 Top-8 contributors
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 4 · Top 8 major fabric-waste contributing locations",
     "Ranked by composite Fabric Waste Hotspot Index (FWHI, 0-100)")
oth = gcl_u[~gcl_u.top8]
oth.plot(ax=ax, markersize=30, color="#9CA3AF", zorder=3)
tcol = {"Critical": MADDER, "High": SAFFRON}
for t_, col in tcol.items():
    s_ = gcl_u[gcl_u.tier == t_]
    s_.plot(ax=ax, markersize=s_.FWHI * 6, color=col, edgecolor="white", lw=1, zorder=4, alpha=0.9)
for _, r in gcl_u[gcl_u.top8].iterrows():
    ax.text(r.geometry.x, r.geometry.y, str(r["rank"]), ha="center", va="center", fontsize=9, fontweight="bold",
            color="white", zorder=5)
label(ax, gcl_u, only=lambda r: r.top8)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=MADDER, ms=14, label="Critical (rank 1-2)"),
                   Line2D([], [], marker="o", ls="", color=SAFFRON, ms=11, label="High (rank 3-8)"),
                   Line2D([], [], marker="o", ls="", color="#9CA3AF", ms=6, label="Moderate")],
          loc="lower left", bbox_to_anchor=(0.0, 0.11), frameon=False, labelspacing=1.2)
save(fig, "m04_top8_major_contributors.png")

# M5 buffers & proximity
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 5 · Buffer & proximity analysis around top-8 hotspots",
     "10 / 25 / 50 km service buffers; share of state fabric waste captured per ring")
for r, col, a in ((50_000, "#FDE7C8", .55), (25_000, "#F9B97A", .55), (10_000, "#E4572E", .5)):
    gpd.GeoSeries([top_u.buffer(r).union_all()], crs=UTM).intersection(state_u.geometry.iloc[0]).plot(
        ax=ax, color=col, alpha=a, zorder=2, edgecolor="none")
gss_u.plot(ax=ax, markersize=6, color=INDIGO, zorder=4)
label(ax, gcl_u, only=lambda r: r.top8)
h = [Patch(fc=c, alpha=.7, label=f"{k} km  ->  {p}% of waste") for c, k, p in
     zip(["#E4572E", "#F9B97A", "#FDE7C8"], buf_df.buffer_km, buf_df.pct_of_state_waste)]
ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 0.11), frameon=False, title="Buffer ring")
save(fig, "m05_buffer_proximity_analysis.png")

# M6 proposed facilities
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 6 · Proposed fabric waste management facilities",
     f"{K} regional recycling hubs (p-median), 8 segregation units, 41 collection points, 3 co-processing kilns")
cp = gfacs[gfacs["type"] == "Collection point"]; cp.plot(ax=ax, marker="o", markersize=12, color=TEAL, zorder=3)
sg = gfacs[gfacs["type"] == "Segregation unit"]; sg.plot(ax=ax, marker="s", markersize=70, color=SAFFRON, edgecolor=INK, lw=.6, zorder=4)
kl = gfacs[gfacs["type"].str.startswith("Co-processing")]; kl.plot(ax=ax, marker="^", markersize=120, color="#6B7280", edgecolor=INK, zorder=4)
hubs.plot(ax=ax, marker="*", markersize=650, color=MADDER, edgecolor="white", lw=1, zorder=5)
for _, h_ in hubs.iterrows():
    ax.annotate(f"{h_.hub_no}: {h_.site}\n{h_.design_capacity_tpd} t/day", (h_.geometry.x, h_.geometry.y),
                xytext=(18, -6), textcoords="offset points", fontsize=8.5, fontweight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=MADDER, lw=.8))
for _, k_ in kilns.iterrows():
    ax.annotate(k_.site.split(" - ")[0], (k_.geometry.x, k_.geometry.y), xytext=(8, -14),
                textcoords="offset points", fontsize=7, color=MUTED)
ax.legend(handles=[Line2D([], [], marker="*", ls="", color=MADDER, ms=18, label="Regional recycling hub"),
                   Line2D([], [], marker="s", ls="", color=SAFFRON, mec=INK, ms=9, label="Segregation & baling unit"),
                   Line2D([], [], marker="o", ls="", color=TEAL, ms=6, label="Fabric collection point"),
                   Line2D([], [], marker="^", ls="", color="#6B7280", mec=INK, ms=10, label="Cement kiln co-processing")],
          loc="lower left", bbox_to_anchor=(0.0, 0.11), frameon=False, labelspacing=1.2)
save(fig, "m06_proposed_facilities.png")

# M7 routes
fig, ax = plt.subplots(figsize=(11, 9))
base(ax, "Map 7 · Optimised waste transportation routes",
     "Tier 1 milk-runs (NN + 2-opt TSP) · Tier 2 trunk to hub · Tier 3 residue to kiln  (road km = 1.3 × straight line)")
rs = {"Tier 1 - collection milk-run": (TEAL, 1.4, "-"), "Tier 2 - trunk to hub": (INDIGO, 2.4, "-"),
      "Tier 3 - residue to co-processing": ("#6B7280", 1.6, "--")}
for t_, (col, lw, ls) in rs.items():
    groutes[groutes.tier == t_].plot(ax=ax, color=col, linewidth=lw, linestyle=ls, zorder=3)
gss_u.plot(ax=ax, markersize=8, color=TEAL, zorder=4)
gcl_u.plot(ax=ax, marker="s", markersize=30, color=SAFFRON, edgecolor=INK, lw=.5, zorder=4)
hubs.plot(ax=ax, marker="*", markersize=500, color=MADDER, edgecolor="white", zorder=5)
kilns.plot(ax=ax, marker="^", markersize=90, color="#6B7280", edgecolor=INK, zorder=5)
for _, h_ in hubs.iterrows():
    ax.annotate(h_.hub_no, (h_.geometry.x, h_.geometry.y), xytext=(10, 8), textcoords="offset points",
                fontsize=9, fontweight="bold", color=MADDER)
ax.legend(handles=[Line2D([], [], color=c, lw=l, ls=s, label=t) for t, (c, l, s) in rs.items()]
          + [Line2D([], [], marker="*", ls="", color=MADDER, ms=14, label="Recycling hub")],
          loc="lower left", bbox_to_anchor=(0.0, 0.11), frameon=False)
save(fig, "m07_optimised_routes.png")

# Inset zoom: Surat-South Gujarat corridor milk-runs
fig, ax = plt.subplots(figsize=(8, 8))
dist_w.plot(ax=ax, color=LAND, edgecolor="#C7CBD1", lw=.6)
for t_, (col, lw, ls) in rs.items():
    groutes[groutes.tier == t_].plot(ax=ax, color=col, linewidth=lw * 1.4, linestyle=ls, zorder=3)
z = gss_u[gss_u.cluster_id.isin(["C01", "C10", "C04", "C05"])]
z.plot(ax=ax, markersize=30, color=TEAL, zorder=4)
for _, s_ in z.iterrows():
    ax.annotate(s_.site, (s_.geometry.x, s_.geometry.y), xytext=(5, 4), textcoords="offset points", fontsize=7.5)
hubs.plot(ax=ax, marker="*", markersize=600, color=MADDER, edgecolor="white", zorder=5)
bx = z.total_bounds
ax.set_xlim(bx[0] - 25_000, bx[2] + 25_000); ax.set_ylim(bx[1] - 20_000, bx[3] + 20_000); ax.set_axis_off()
ax.set_title("Map 7a · South Gujarat corridor - collection milk-runs (inset)", loc="left", fontsize=13)
save(fig, "m07a_south_gujarat_route_inset.png")

# =========================================================================== CHARTS
def clean(ax):
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)

c = cl.sort_values("FWHI")
fig, ax = plt.subplots(figsize=(9, 6))
cols = [MADDER if t == "Critical" else SAFFRON if t == "High" else "#C7CBD1" for t in c.tier]
ax.barh(c.short, c.FWHI, color=cols)
for y, (v, w_) in enumerate(zip(c.FWHI, c.waste_tpd)):
    ax.text(v + 1, y, f"{v:.0f}  ({w_:.0f} t/d)", va="center", fontsize=8.5, color=INK)
ax.set_xlabel("Fabric Waste Hotspot Index (0-100)"); ax.set_xlim(0, 118); clean(ax)
ax.set_title("Cluster ranking by FWHI", loc="left")
fig.savefig(CHARTS / "c01_fwhi_ranking.png", dpi=200, bbox_inches="tight"); plt.close(fig)

c = cl.head(TOP_N).iloc[::-1]
fig, ax = plt.subplots(figsize=(9, 5.5))
left = np.zeros(len(c))
for col_, lab, colr in zip(wcols, ["Spinning", "Weaving", "Processing", "Garmenting"], [TEAL, INDIGO, MADDER, SAFFRON]):
    ax.barh(c.short, c[col_], left=left, color=colr, label=lab); left += c[col_].values
ax.legend(frameon=False, ncol=4, loc="lower left", bbox_to_anchor=(0.0, 0.11)); ax.set_xlabel("Estimated fabric waste (t/day)"); clean(ax)
ax.set_title("Top-8: waste by source activity", loc="left")
fig.savefig(CHARTS / "c02_waste_by_activity.png", dpi=200, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(pm.k_hubs, pm.avg_haul_km, marker="o", color=INDIGO, lw=2)
ax.scatter([K], pm.loc[pm.k_hubs == K, "avg_haul_km"], s=180, color=MADDER, zorder=5)
for k_, v in zip(pm.k_hubs, pm.avg_haul_km):
    ax.text(k_, v + 4, f"{v} km", ha="center", fontsize=9)
ax.set_xlabel("Number of regional hubs (k)"); ax.set_ylabel("Avg. weighted haul distance (km)"); clean(ax)
ax.set_title("p-median: haul distance vs. number of hubs", loc="left")
fig.savefig(CHARTS / "c03_pmedian_elbow.png", dpi=200, bbox_inches="tight"); plt.close(fig)

print("Summary:", summary)
print(cl[["rank", "short", "waste_tpd", "share_pct", "FWHI", "tier"]].to_string(index=False))
print(buf_df.to_string(index=False)); print(pm.to_string(index=False))
print(hubs.drop(columns="geometry").to_string(index=False))
print(rt.to_string(index=False))
print(dist_u[["district", "waste_tpd", "GiZ", "gi_class"]].sort_values("GiZ", ascending=False).head(10).to_string(index=False))
