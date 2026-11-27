"""
QGIS pipeline for the Gujarat fabric-waste GIS (QGIS 3.34 LTR, PyQGIS, headless).

What it does
  1. Loads the analysis layers (data/processed) and the OpenStreetMap extract (qgis/data/osm_gujarat.gpkg)
  2. Runs QGIS Processing algorithms:
       native:dissolve                        Gujarat boundary from 34 districts
       qgis:heatmapkerneldensityestimation   kernel density of fabric waste (20 km, 1 km pixels)
       gdal:cliprasterbymasklayer            clip the density raster to Gujarat
       native:buffer (dissolved) + clip      10 / 25 / 50 km rings around the top-8 hotspots
       native:serviceareafromlayer           25 / 50 km road-network catchments of the 4 hubs (OSM roads)
       native:shortestpathpointtolayer       road-network shortest paths, hub -> assigned clusters
  3. Styles every layer, builds 9 print layouts (A4 landscape) with map frame, lat/long grid,
     legend, scale bar, north arrow, India locator inset, sources and CRS note
  4. Exports each layout to PNG (200 dpi) and PDF, merges a PDF map book,
     and saves the project as qgis/Gujarat_Fabric_Waste_GIS.qgz (relative paths)

Run:  QT_QPA_PLATFORM=offscreen python3.12 qgis/build_qgis_project.py
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.append("/usr/share/qgis/python/plugins")
from qgis.core import (  # noqa: E402
    Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsColorRampShader, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsFeature, QgsField, QgsFillSymbol, QgsGeometry, QgsLayerTreeLayer, QgsLayout,
    QgsLayoutExporter, QgsLayoutFrame, QgsLayoutItemAttributeTable, QgsLayoutItemLabel, QgsLayoutItemLegend,
    QgsLayoutItemMap, QgsLayoutItemMapGrid, QgsLayoutItemMapOverview, QgsLayoutItemPicture, QgsLayoutItemScaleBar,
    QgsLayoutItemShape, QgsLayoutMeasurement, QgsLayoutPoint, QgsLayoutSize, QgsLayoutTableColumn, QgsLegendStyle,
    QgsLineSymbol, QgsMarkerSymbol, QgsNetworkAccessManager, QgsPalLayerSettings, QgsPointXY, QgsPrintLayout,
    QgsProject, QgsProperty, QgsRasterLayer, QgsRasterShader, QgsRectangle, QgsRendererCategory,
    QgsRuleBasedRenderer, QgsSettings, QgsSimpleMarkerSymbolLayer, QgsSimpleMarkerSymbolLayerBase,
    QgsSingleBandPseudoColorRenderer, QgsSymbolLayer, QgsTextBufferSettings, QgsTextFormat, QgsUnitTypes,
    QgsVectorFileWriter, QgsVectorLayer, QgsVectorLayerSimpleLabeling, QgsWkbTypes,
)
from qgis.PyQt.QtCore import QVariant, Qt  # noqa: E402
from qgis.PyQt.QtCore import QSize  # noqa: E402
from qgis.PyQt.QtGui import QColor, QFont, QFontDatabase, QPainter  # noqa: E402
from qgis.core import QgsMapSettings, QgsMapRendererParallelJob, QgsDataDefinedSizeLegend, QgsSizeScaleTransformer, QgsColorRampLegendNodeSettings, QgsMapLayerLegendUtils  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
QDIR = ROOT / "qgis"
DATA, OUT, LAY = QDIR / "data", QDIR / "processing", QDIR / "layouts"
PROC = ROOT / "data/processed"
for d in (OUT, LAY):
    d.mkdir(parents=True, exist_ok=True)

QgsApplication.setPrefixPath("/usr", True)
app = QgsApplication([], False)
app.initQgis()
from processing.core.Processing import Processing  # noqa: E402

Processing.initialize()
import processing  # noqa: E402

# network through the session proxy (tiles for the basemaps)
if os.environ.get("HTTPS_PROXY"):
    u = urlparse(os.environ["HTTPS_PROXY"])
    s = QgsSettings()
    s.setValue("proxy/proxyEnabled", True); s.setValue("proxy/proxyType", "HttpProxy")
    s.setValue("proxy/proxyHost", u.hostname); s.setValue("proxy/proxyPort", str(u.port))
    QgsNetworkAccessManager.instance().setupDefaultProxyAndCache()

for f in (ROOT / "presentation/fonts").glob("*.ttf"):
    QFontDatabase.addApplicationFont(str(f))
SERIF, SANS, MONO = "Instrument Serif", "Atkinson Hyperlegible", "IBM Plex Mono"
BG, LAND, EDGE, TEXT, MUTED = "#0B1026", "#172452", "#2E3F78", "#F4F1EA", "#A4ACCB"
HOT, GOLD, MINT, ROSE, PLUM, DEEP = "#FF6A3D", "#F5B841", "#3DDCB4", "#E85D9E", "#8E2C6E", "#3B2B6B"

UTM = QgsCoordinateReferenceSystem("EPSG:32643")
WGS = QgsCoordinateReferenceSystem("EPSG:4326")
project = QgsProject.instance()
project.setCrs(UTM)
project.setEllipsoid("EPSG:7030")
project.setTitle("Gujarat Fabric Waste GIS")

# ============================================================== helpers


def vlayer(path, name, layer=None):
    uri = f"{path}|layername={layer}" if layer else str(path)
    lyr = QgsVectorLayer(uri, name, "ogr")
    assert lyr.isValid(), f"invalid layer {name}: {uri}"
    return lyr


def save_gpkg(lyr, path, name=None):
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = "GPKG"
    opts.layerName = name or Path(path).stem
    err = QgsVectorFileWriter.writeAsVectorFormatV3(lyr, str(path), project.transformContext(), opts)
    assert err[0] == QgsVectorFileWriter.NoError, err
    return vlayer(path, name or Path(path).stem, name or Path(path).stem)


def run(alg, params):
    return processing.run(alg, params)


def xyz(name, path, tint=None, opacity=1.0, blend=None):
    url = f"type=xyz&url=https://server.arcgisonline.com/ArcGIS/rest/services/{path}/MapServer/tile/{{z}}/{{y}}/{{x}}&zmax=18&zmin=0"
    lyr = QgsRasterLayer(url, name, "wms")
    assert lyr.isValid(), name
    if tint:
        hs = lyr.hueSaturationFilter()
        hs.setColorizeOn(True); hs.setColorizeColor(QColor(tint)); hs.setColorizeStrength(70)
        bc = lyr.brightnessFilter(); bc.setBrightness(-10); bc.setContrast(10)
    lyr.renderer().setOpacity(opacity)
    if blend is not None:
        lyr.setBlendMode(blend)
    return lyr


def text_format(family, size, color, bold=False, buffer=None):
    tf = QgsTextFormat()
    f = QFont(family); f.setBold(bold)
    tf.setFont(f); tf.setSize(size); tf.setSizeUnit(QgsUnitTypes.RenderPoints); tf.setColor(QColor(color))
    if buffer:
        b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(1.0); b.setColor(QColor(buffer)); b.setOpacity(0.85)
        tf.setBuffer(b)
    return tf


def label(lyr, expr, size=8, color=TEXT, bold=True, filt=None, buffer=BG, placement=None, dist=1.6):
    pal = QgsPalLayerSettings()
    pal.isExpression = True
    pal.fieldName = f"CASE WHEN {filt} THEN {expr} END" if filt else expr
    pal.setFormat(text_format(SANS, size, color, bold, buffer))
    pal.placement = placement if placement is not None else Qgis.LabelPlacement.OrderedPositionsAroundPoint
    pal.dist = dist
    lyr.setLabeling(QgsVectorLayerSimpleLabeling(pal)); lyr.setLabelsEnabled(True)


def marker(shape, size, fill, stroke=BG, stroke_w=0.3, alpha=1.0):
    sym = QgsMarkerSymbol.createSimple({"name": shape, "size": str(size), "color": fill, "outline_color": stroke,
                                       "outline_width": str(stroke_w)})
    sym.setOpacity(alpha)
    return sym


def line(color, width, alpha=1.0, dash=False):
    sym = QgsLineSymbol.createSimple({"line_color": color, "line_width": str(width), "capstyle": "round", "joinstyle": "round",
                                     "line_style": "dash" if dash else "solid"})
    sym.setOpacity(alpha)
    return sym


def fill(color, alpha, stroke="no", stroke_color=EDGE, stroke_w=0.2):
    c = QColor(color)
    return QgsFillSymbol.createSimple({"color": f"{c.red()},{c.green()},{c.blue()},{int(round(alpha * 255))}", "outline_style": stroke, "outline_color": stroke_color,
                                       "outline_width": str(stroke_w)})


def single(lyr, sym):
    lyr.renderer().setSymbol(sym); lyr.triggerRepaint()


# ============================================================== 1. load inputs
roads = vlayer(DATA / "osm_gujarat.gpkg", "OSM roads (motorway–tertiary)", "roads")
industrial = vlayer(DATA / "osm_gujarat.gpkg", "OSM industrial land use", "industrial_landuse")
districts = vlayer(PROC / "districts_gi.geojson", "District boundaries")
clusters = vlayer(PROC / "clusters_ranked.geojson", "Textile clusters (t/day)")
sites = vlayer(PROC / "waste_generator_sites.geojson", "Industrial estates · collection points")
facilities = vlayer(PROC / "proposed_facilities.geojson", "Proposed facilities")
routes = vlayer(PROC / "optimised_routes.geojson", "OSRM routes (milk-runs, trunks, residue)")
baseline = vlayer(PROC / "baseline_routes_panipat.geojson", "Status quo: routes to Panipat")
states = vlayer(ROOT / "data/raw/india_states_simplified.geojson", "Indian states")

# cluster -> hub assignment from the analysis tables
assign = {r["short"]: r for r in csv.DictReader(open(ROOT / "outputs/tables/t6_proximity_cluster_to_hub.csv"))}
hubs_tbl = list(csv.DictReader(open(ROOT / "outputs/tables/t5_proposed_recycling_hubs.csv")))

# ============================================================== 2. QGIS Processing
print("processing: boundary, density, buffers")
boundary = save_gpkg(run("native:dissolve", {"INPUT": districts, "FIELD": [], "OUTPUT": "memory:"})["OUTPUT"],
                     OUT / "gujarat_boundary.gpkg", "gujarat_boundary")
boundary.setName("Gujarat boundary")
boundary_utm = run("native:reprojectlayer", {"INPUT": boundary, "TARGET_CRS": UTM, "OUTPUT": str(OUT / "gujarat_boundary_utm.gpkg")})["OUTPUT"]
sites_utm = run("native:reprojectlayer", {"INPUT": sites, "TARGET_CRS": UTM, "OUTPUT": "memory:"})["OUTPUT"]
kde_raw = run("qgis:heatmapkerneldensityestimation", {"INPUT": sites_utm, "RADIUS": 20000, "PIXEL_SIZE": 1000,
                                                      "WEIGHT_FIELD": "site_waste_tpd", "KERNEL": 0, "DECAY": 0,
                                                      "OUTPUT_VALUE": 0, "OUTPUT": str(OUT / "kde_raw.tif")})["OUTPUT"]
kde_path = run("gdal:cliprasterbymasklayer", {"INPUT": kde_raw, "MASK": boundary_utm, "NODATA": 0, "CROP_TO_CUTLINE": True,
                                             "KEEP_RESOLUTION": True, "OUTPUT": str(OUT / "kde_fabric_waste_density.tif")})["OUTPUT"]
kde = QgsRasterLayer(kde_path, "Kernel density (relative)")
assert kde.isValid()

clusters_utm = run("native:reprojectlayer", {"INPUT": clusters, "TARGET_CRS": UTM, "OUTPUT": "memory:"})["OUTPUT"]
top8 = run("native:extractbyexpression", {"INPUT": clusters_utm, "EXPRESSION": '"rank" <= 8', "OUTPUT": "memory:"})["OUTPUT"]
rings = {}
for km in (50, 25, 10):
    b = run("native:buffer", {"INPUT": top8, "DISTANCE": km * 1000, "SEGMENTS": 32, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
    c = run("native:clip", {"INPUT": b, "OVERLAY": boundary_utm, "OUTPUT": str(OUT / f"buffer_{km}km_top8.gpkg")})["OUTPUT"]
    rings[km] = vlayer(c, f"{km} km buffer (top-8)")

print("processing: road network (OSM) service areas + shortest paths")
REUSE = os.environ.get("REUSE_NETWORK") == "1" and (OUT / "network_shortest_paths.gpkg").exists()
hub_pts = run("native:extractbyexpression", {"INPUT": facilities, "EXPRESSION": "\"type\" = 'Recycling hub'", "OUTPUT": "memory:"})["OUTPUT"]
hub_pts_utm = run("native:reprojectlayer", {"INPUT": hub_pts, "TARGET_CRS": UTM, "OUTPUT": str(OUT / "recycling_hubs_utm.gpkg")})["OUTPUT"]
if REUSE:  # set REUSE_NETWORK=1 to skip the slow network analysis and reuse its saved outputs
    svc = {km: vlayer(OUT / f"service_area_{km}km_roads.gpkg", f"Road-network catchment ≤ {km} km") for km in (50, 25)}
    netpaths = vlayer(OUT / "network_shortest_paths.gpkg", "QGIS network shortest paths (hub → cluster)")
    print("network: reused saved outputs")
else:
    roads_utm = run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": UTM, "OUTPUT": "memory:"})["OUTPUT"]
    svc = {}
    for km in (50, 25):
        r = run("native:serviceareafromlayer", {"INPUT": roads_utm, "STRATEGY": 0, "DEFAULT_DIRECTION": 2, "TOLERANCE": 25,
                                                "START_POINTS": hub_pts_utm, "TRAVEL_COST2": km * 1000, "INCLUDE_BOUNDS": False,
                                                "OUTPUT_LINES": str(OUT / f"service_area_{km}km_roads.gpkg")})
        svc[km] = vlayer(r["OUTPUT_LINES"], f"Road-network catchment ≤ {km} km")

    hub_layer = vlayer(hub_pts_utm, "Recycling hubs")
    paths, validation = [], []
    for hf in hub_layer.getFeatures():
        hub_name = hf["facility"]
        hub_no = hub_name.split()[0]
        hp = hf.geometry().asPoint()
        ends = QgsVectorLayer("Point?crs=EPSG:32643&field=cluster:string&field=osrm_km:double&field=hub:string", "ends", "memory")
        feats = []
        for cf in clusters_utm.getFeatures():
            a = assign.get(cf["short"])
            if a and a["hub"] == hub_no and float(a["road_km_to_hub"]) > 1:
                f = QgsFeature(ends.fields()); f.setGeometry(cf.geometry())
                f.setAttributes([cf["short"], float(a["road_km_to_hub"]), hub_no]); feats.append(f)
        if not feats:
            continue
        ends.dataProvider().addFeatures(feats); ends.updateExtents()
        r = run("native:shortestpathpointtolayer", {"INPUT": roads_utm, "STRATEGY": 0, "DEFAULT_DIRECTION": 2, "TOLERANCE": 25,
                                                    "START_POINT": f"{hp.x()},{hp.y()} [EPSG:32643]", "END_POINTS": ends,
                                                    "OUTPUT": "memory:"})["OUTPUT"]
        for pf in r.getFeatures():
            validation.append({"hub": hub_no, "cluster": pf["cluster"], "qgis_network_km": round(pf["cost"] / 1000, 1),
                               "osrm_km": pf["osrm_km"], "difference_pct": round((pf["cost"] / 1000 - pf["osrm_km"]) / pf["osrm_km"] * 100, 1)})
        paths.append(r)
    merged = run("native:mergevectorlayers", {"LAYERS": paths, "CRS": UTM, "OUTPUT": str(OUT / "network_shortest_paths.gpkg")})["OUTPUT"]
    netpaths = vlayer(merged, "QGIS network shortest paths (hub → cluster)")
    with open(OUT / "network_validation_qgis_vs_osrm.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(validation[0])); w.writeheader(); w.writerows(validation)
    print("network validation:", json.dumps(validation, indent=0)[:600])

# Panipat point + segregation units / collection points / kilns as separate layers
panipat = QgsVectorLayer("Point?crs=EPSG:4326&field=name:string", "Panipat recycling cluster", "memory")
f = QgsFeature(panipat.fields()); f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(76.968, 29.391))); f.setAttributes(["Panipat"])
panipat.dataProvider().addFeatures([f]); panipat = save_gpkg(panipat, OUT / "panipat.gpkg", "panipat"); panipat.setName("Panipat (national recycling hub)")


def subset(lyr, expr, name):
    l2 = vlayer(lyr.source(), name); l2.setSubsetString(expr); return l2


seg = subset(facilities, "\"type\" = 'Segregation unit'", "Segregation & baling units")
cps = subset(facilities, "\"type\" = 'Collection point'", "Collection points")
hubs = subset(facilities, "\"type\" = 'Recycling hub'", "Regional recycling hubs")
kilns = subset(facilities, "\"type\" = 'Co-processing kiln'", "Cement-kiln co-processing")
t1 = subset(routes, "\"tier\" = 'T1'", "Tier 1 · milk-run (OSRM)")
t2 = subset(routes, "\"tier\" = 'T2'", "Tier 2 · trunk to hub (OSRM)")
t3 = subset(routes, "\"tier\" = 'T3'", "Tier 3 · residue to kiln (OSRM)")
surat_t1 = subset(routes, "\"tier\" = 'T1' AND \"label\" = 'Surat'", "Surat milk-run (OSRM)")

# ============================================================== 3. styling
base_dark = xyz("Esri World Dark Gray Base", "Canvas/World_Dark_Gray_Base", tint="#22307A")
hillshade = xyz("Esri World Hillshade (dark)", "Elevation/World_Hillshade_Dark", opacity=0.30, blend=QPainter.CompositionMode_Multiply)
imagery = xyz("Esri World Imagery", "World_Imagery")
imagery.brightnessFilter().setBrightness(-25); imagery.brightnessFilter().setContrast(5)

rules = QgsRuleBasedRenderer(QgsLineSymbol())
root = rules.rootRule(); root.children().clear() if False else None
for expr, col, w, a, lbl in [("\"highway\" IN ('motorway','trunk','motorway_link','trunk_link')", "#4E62B0", 0.32, 0.7, "Motorway / trunk"),
                             ("\"highway\" IN ('primary','primary_link')", "#3D4E95", 0.2, 0.6, "Primary road"),
                             ("\"highway\" IN ('secondary','secondary_link')", "#334280", 0.14, 0.5, "Secondary road"),
                             ("\"highway\" = 'tertiary'", "#2B376B", 0.09, 0.4, "Tertiary road")]:
    root.appendChild(QgsRuleBasedRenderer.Rule(line(col, w, a), filterExp=expr, label=lbl))
root.removeChildAt(0) if root.children() and root.children()[0].filterExpression() == "" else None
roads.setRenderer(rules)

single(districts, fill(LAND, 0.0, "solid", "#3A4C8F", 0.18))
dist_gi = vlayer(PROC / "districts_gi.geojson", "Getis-Ord Gi* hot spots")
cats = [("Hot spot 99%", HOT, 0.85), ("Hot spot 95%", "#D9573A", 0.75), ("Hot spot 90%", PLUM, 0.7),
        ("Not significant", LAND, 0.15), ("Cold spot", "#2B6CB0", 0.7)]
dist_gi.setRenderer(QgsCategorizedSymbolRenderer("gi_class", [QgsRendererCategory(v, fill(c, a, "solid", "#3A4C8F", 0.2), v) for v, c, a in cats]))
label(dist_gi, "\"district\" || '\\n' || 'z = ' || format_number(\"GiZ\", 2)", size=6.5, bold=False,
      filt="\"gi_class\" <> 'Not significant' OR \"district\" IN ('Ahmedabad','Kutch','Rajkot')",
      placement=Qgis.LabelPlacement.OverPoint)
single(boundary, fill(LAND, 0.0, "solid", "#7C8FD6", 0.5))
single(states, fill("#141C44", 1.0, "solid", "#4A5C9E", 0.35))
states_inset = vlayer(ROOT / "data/raw/india_states_simplified.geojson", "India (inset)")
states_inset.setRenderer(QgsCategorizedSymbolRenderer("state", [
    QgsRendererCategory("Gujarat", fill(HOT, 0.9, "solid", HOT, 0.2), "Gujarat"),
    QgsRendererCategory(None, fill("#26325F", 1.0, "solid", "#3A4C8F", 0.1), "Other states")]))

centres = vlayer(PROC / "clusters_ranked.geojson", "Cluster centres")
single(centres, marker("circle", 1.4, TEXT, BG, 0.2))
label(centres, "lpad(to_string(\"rank\"),2,'0') || '  ' || \"short\"", size=7.5, filt='"rank" <= 8')
surat_sites = subset(sites, "\"cluster_id\" = 'C01'", "Surat industrial estates")
single(surat_sites, marker("circle", 2.4, MINT, BG, 0.3))
label(surat_sites, "\"site\"", size=7.5, color=TEXT, bold=True)
csym = marker("circle", 4, HOT, TEXT, 0.25, 0.75)
size_prop = QgsProperty.fromField("waste_tpd")
size_prop.setTransformer(QgsSizeScaleTransformer(QgsSizeScaleTransformer.Flannery, 1, 800, 2.2, 20, 2.2, 0.57))
csym.setDataDefinedSize(size_prop)
single(clusters, csym)
ddsl = QgsDataDefinedSizeLegend()
ddsl.setLegendType(QgsDataDefinedSizeLegend.LegendCollapsed)
ddsl.setClasses([QgsDataDefinedSizeLegend.SizeClass(v, f"{v:g} t/day") for v in (762, 250, 50, 10)])
ddsl.setTitle("Fabric waste (t/day)")
ddsl.setTextFormat(text_format(SANS, 7.5, TEXT)) if hasattr(ddsl, "setTextFormat") else None
ddsl.setLineSymbol(line(MUTED, 0.15)) if hasattr(ddsl, "setLineSymbol") else None
clusters.renderer().setDataDefinedSizeLegend(ddsl)
label(clusters, "lpad(to_string(\"rank\"),2,'0') || '  ' || \"short\"", size=7.5, filt='"rank" <= 8')
single(sites, marker("circle", 1.5, MINT, BG, 0.15))
single(cps, marker("circle", 1.6, MINT, BG, 0.15))
single(seg, marker("square", 3.0, GOLD, BG, 0.3))
single(hubs, marker("star", 6.5, HOT, TEXT, 0.35))
label(hubs, "regexp_substr(\"facility\", '^(RH\\\\d)') || '  ' || \"capacity_tpd\" || ' t/day'", size=7.5, color=TEXT)
single(kilns, marker("triangle", 3.4, MUTED, BG, 0.3))
label(kilns, "regexp_replace(\"facility\", ' - .*', '')", size=6, bold=False, color=MUTED)
single(t1, line(MINT, 0.45, 0.9)); single(t2, line(GOLD, 0.7, 0.9)); single(t3, line(ROSE, 0.5, 0.9, dash=True))
single(surat_t1, line(MINT, 0.9, 1.0))
single(netpaths, line(GOLD, 0.8, 0.95))
single(svc[50], line(GOLD, 0.16, 0.55)); single(svc[25], line(MINT, 0.26, 0.9))
for km, col, a in ((50, DEEP, 0.75), (25, PLUM, 0.7), (10, HOT, 0.7)):
    single(rings[km], fill(col, a))
single(baseline, line(HOT, 0.35, 0.75))
single(panipat, marker("star", 6, GOLD, TEXT, 0.3))
label(panipat, "'Panipat'", size=8)
single(industrial, fill(ROSE, 0.18, "solid", GOLD, 0.35))

# KDE raster: pseudo-colour with transparent low end
prov = kde.dataProvider(); stats = prov.bandStatistics(1)
vmax = stats.maximumValue
ramp = [(0.0, QColor(0, 0, 0, 0), ""), (0.4, QColor(59, 43, 107, 70), ""), (2.0, QColor(59, 43, 107, 200), "very low"),
        (6.0, QColor(PLUM), "low"), (20.0, QColor(HOT), "medium"), (60.0, QColor(GOLD), "high"),
        (250.0, QColor("#FFF3C4"), "very high"), (vmax, QColor("#FFFFFF"), "")]
shader_fn = QgsColorRampShader(0, vmax)
shader_fn.setColorRampType(QgsColorRampShader.Interpolated)
shader_fn.setColorRampItemList([QgsColorRampShader.ColorRampItem(v, c, lbl) for v, c, lbl in ramp])
lset = QgsColorRampLegendNodeSettings(); lset.setMinimumLabel("low"); lset.setMaximumLabel("high")
shader_fn.setLegendSettings(lset)
sh = QgsRasterShader(); sh.setRasterShaderFunction(shader_fn)
kde.setRenderer(QgsSingleBandPseudoColorRenderer(prov, 1, sh))


# ============================================================== live layer (updated hourly by live/update_air_quality.py)
LIVE_URL = ("https://raw.githubusercontent.com/SharmaAbhimanyueco/SharmaAbhimanyueco/"
            "claude/gujarat-fabric-waste-gis-0orz1e/gujarat-fabric-waste-gis/live/air_quality_latest.geojson")
live_local = ROOT / "live/air_quality_latest.geojson"
live = QgsVectorLayer(LIVE_URL, "LIVE · PM2.5 now (hourly, CAMS via Open-Meteo)", "ogr")
if not live.isValid():
    print("live URL not reachable yet; using the local copy")
    live = vlayer(live_local, "LIVE · PM2.5 now (hourly, CAMS via Open-Meteo)")
live_meta = json.loads(live_local.read_text())
OBSERVED = live_meta.get("observed_local", "")
BANDS = [("Good", MINT), ("Satisfactory", "#A3D977"), ("Moderately polluted", GOLD), ("Poor", HOT), ("Very poor", ROSE), ("Severe", PLUM)]
live.setRenderer(QgsCategorizedSymbolRenderer("naqi_pm25_band", [
    QgsRendererCategory(b, marker("circle", 5.2, c, BG, 0.5, 0.95), f"{b}") for b, c in BANDS]))
label(live, "\"name\" || '  ' || format_number(\"pm2_5\", 1)", size=7.2, filt="\"kind\" = 'Textile cluster' AND \"rank\" <= 8")
live.setAutoRefreshInterval(3600 * 1000)
if hasattr(Qgis, "AutoRefreshMode"):
    live.setAutoRefreshMode(Qgis.AutoRefreshMode.ReloadData)
else:
    live.setAutoRefreshEnabled(True)
print("live layer ok", live.isValid(), live.featureCount(), flush=True)

print('styling done', flush=True)
# ============================================================== 4. project tree
tree = project.layerTreeRoot()
groups = {}
for g in ["Live data", "Proposed network", "QGIS processing outputs", "Analysis layers", "OpenStreetMap", "Context", "Basemaps (Esri)"]:
    groups[g] = tree.addGroup(g)
membership = {
    "Live data": [live],
    "Proposed network": [hubs, seg, cps, kilns, t1, t2, t3, surat_t1],
    "QGIS processing outputs": [netpaths, svc[25], svc[50], rings[10], rings[25], rings[50], kde, boundary],
    "Analysis layers": [clusters, centres, sites, surat_sites, dist_gi, baseline, panipat],
    "OpenStreetMap": [roads, industrial],
    "Context": [districts, states, states_inset],
    "Basemaps (Esri)": [hillshade, base_dark, imagery],
}
for g, lyrs in membership.items():
    for l in lyrs:
        project.addMapLayer(l, False)
        groups[g].addLayer(l)
for name in ("India (inset)", "Esri World Imagery", "Status quo: routes to Panipat", "Surat milk-run (OSRM)"):
    for l in project.mapLayersByName(name):
        tree.findLayer(l.id()).setItemVisibilityChecked(False)

print('tree done', flush=True)
# ============================================================== 5. layouts
PAGE_W, PAGE_H = 297, 210
MAP_X, MAP_Y, MAP_W, MAP_H = 8, 8, 196, 194
PX = 212  # right panel x
TOTAL = 10


def add_label(layout, text, x, y, w, h, family, size, color, bold=False, halign=Qt.AlignLeft, valign=Qt.AlignTop):
    it = QgsLayoutItemLabel(layout)
    it.setText(text)
    it.setTextFormat(text_format(family, size, color, bold))
    it.setHAlign(halign); it.setVAlign(valign)
    it.attemptMove(QgsLayoutPoint(x, y)); it.attemptResize(QgsLayoutSize(w, h))
    it.setMarginX(0); it.setMarginY(0)
    layout.addLayoutItem(it)
    return it


def fit_extent(ext4326, w_mm, h_mm, pad=0.04):
    tr = QgsCoordinateTransform(WGS, UTM, project)
    e = tr.transformBoundingBox(QgsRectangle(*ext4326))
    cx, cy = e.center().x(), e.center().y()
    ew, eh = e.width() * (1 + pad), e.height() * (1 + pad)
    target = w_mm / h_mm
    if ew / eh > target:
        eh = ew / target
    else:
        ew = eh * target
    return QgsRectangle(cx - ew / 2, cy - eh / 2, cx + ew / 2, cy + eh / 2)


def build_layout(num, key, kicker, title, subtitle, layers, legend_layers, ext4326, sources, grid_deg=1.0,
                 scale_units=50, table=None, inset=True, basemap=None):
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(f"{num:02d} {title}")
    page = layout.pageCollection().pages()[0]
    page.setPageSize(QgsLayoutSize(PAGE_W, PAGE_H))
    layout.pageCollection().setPageStyleSymbol(fill(BG, 1.0))

    m = QgsLayoutItemMap(layout)
    m.attemptMove(QgsLayoutPoint(MAP_X, MAP_Y)); m.attemptResize(QgsLayoutSize(MAP_W, MAP_H))
    m.setCrs(UTM)
    m.setLayers(layers + ([basemap] if basemap else [hillshade, base_dark])); m.setKeepLayerSet(True)
    m.setExtent(fit_extent(ext4326, MAP_W, MAP_H))
    m.setBackgroundColor(QColor(BG))
    m.setFrameEnabled(True); m.setFrameStrokeColor(QColor(EDGE)); m.setFrameStrokeWidth(QgsLayoutMeasurement(0.4))
    g = QgsLayoutItemMapGrid("graticule", m)
    g.setCrs(WGS); g.setIntervalX(grid_deg); g.setIntervalY(grid_deg)
    g.setStyle(QgsLayoutItemMapGrid.Cross); g.setCrossLength(1.2)
    g.setGridLineColor(QColor(MUTED)); g.setGridLineWidth(0.15)
    g.setFrameStyle(QgsLayoutItemMapGrid.Zebra); g.setFrameWidth(1.4)
    g.setFramePenSize(0.2); g.setFramePenColor(QColor(EDGE)); g.setFrameFillColor1(QColor(TEXT)); g.setFrameFillColor2(QColor(BG))
    g.setAnnotationEnabled(True); g.setAnnotationFormat(QgsLayoutItemMapGrid.DecimalWithSuffix); g.setAnnotationPrecision(1 if grid_deg < 1 else 0)
    g.setAnnotationTextFormat(text_format(MONO, 6, MUTED))
    for side in (QgsLayoutItemMapGrid.Left, QgsLayoutItemMapGrid.Right):
        g.setAnnotationDisplay(QgsLayoutItemMapGrid.LatitudeOnly, side)
        g.setAnnotationDirection(QgsLayoutItemMapGrid.Vertical, side)
    for side in (QgsLayoutItemMapGrid.Top, QgsLayoutItemMapGrid.Bottom):
        g.setAnnotationDisplay(QgsLayoutItemMapGrid.LongitudeOnly, side)
    g.setAnnotationPosition(QgsLayoutItemMapGrid.OutsideMapFrame, QgsLayoutItemMapGrid.Bottom)
    g.setAnnotationPosition(QgsLayoutItemMapGrid.OutsideMapFrame, QgsLayoutItemMapGrid.Top)
    g.setAnnotationFrameDistance(1.0)
    m.grids().addGrid(g)
    m.updateBoundingRect()
    layout.addLayoutItem(m)

    # right panel
    add_label(layout, f"MAP {num:02d} / {TOTAL:02d}  ·  {kicker.upper()}", PX, 10, 78, 5, MONO, 7, GOLD)
    add_label(layout, title, PX, 16, 78, 30, SERIF, 23, TEXT)
    add_label(layout, subtitle, PX, 46, 78, 22, SANS, 8.6, MUTED)
    y = 69
    if table is not None:
        # table drawn with layout labels (header + one row per feature), sorted by the sort field
        feats = sorted([f for f in table["layer"].getFeatures() if f[table["sort"]] <= table["max_rank"]], key=lambda f: f[table["sort"]])
        xs, cx = [], PX
        for attr, heading, width in table["columns"]:
            xs.append((attr, heading, width, cx)); cx += width
        for attr, heading, width, x0 in xs:
            add_label(layout, heading, x0, y, width, 4, MONO, 6.6, GOLD, halign=Qt.AlignLeft if attr == "short" else Qt.AlignRight)
        rule = QgsLayoutItemShape(layout); rule.setShapeType(QgsLayoutItemShape.Rectangle)
        rule.attemptMove(QgsLayoutPoint(PX, y + 4.6)); rule.attemptResize(QgsLayoutSize(cx - PX, 0.25))
        rule.setSymbol(fill(EDGE, 1.0)); layout.addLayoutItem(rule)
        for i, f in enumerate(feats):
            ry = y + 6 + i * 4.9
            for attr, heading, width, x0 in xs:
                v = f[attr]
                txt_v = f"{v:,.1f}" if isinstance(v, float) else str(v)
                if attr == "short":
                    x0 += 3
                col = HOT if (f[table["sort"]] == 1) else TEXT
                add_label(layout, txt_v, x0, ry, width, 4.6, SANS, 8.2, col if attr != "short" else TEXT,
                          halign=Qt.AlignLeft if attr == "short" else Qt.AlignRight)
        y += 6 + len(feats) * 4.9 + 3

    leg = QgsLayoutItemLegend(layout)
    leg.setLinkedMap(m); leg.setAutoUpdateModel(False)
    lroot = leg.model().rootGroup(); lroot.clear()
    for l in legend_layers:
        node = lroot.addLayer(l)
        if isinstance(l, QgsRasterLayer):
            for i_n, ln in enumerate(leg.model().layerLegendNodes(node)):
                if "Band" in str(ln.data(Qt.DisplayRole)):
                    QgsMapLayerLegendUtils.setLegendNodeUserLabel(node, i_n, "Relative density, weighted by t/day")
            leg.model().refreshLayerLegend(node)
    leg.setTitle("")
    for comp, (fam, sz, col) in {QgsLegendStyle.Title: (MONO, 7, GOLD), QgsLegendStyle.Group: (MONO, 6.5, GOLD),
                                 QgsLegendStyle.Subgroup: (SANS, 8.2, TEXT), QgsLegendStyle.SymbolLabel: (SANS, 8, TEXT)}.items():
        st = leg.style(comp); st.setTextFormat(text_format(fam, sz, col)); leg.setStyle(comp, st)
    leg.setBackgroundEnabled(False); leg.setFrameEnabled(False)
    leg.setSymbolWidth(5); leg.setSymbolHeight(3.2); leg.setColumnSpace(2); leg.setBoxSpace(0)
    leg.setWrapString("|")
    leg.attemptMove(QgsLayoutPoint(PX, y)); leg.setResizeToContents(True)
    layout.addLayoutItem(leg)

    if inset:
        im = QgsLayoutItemMap(layout)
        im.attemptMove(QgsLayoutPoint(PX + 38, 150)); im.attemptResize(QgsLayoutSize(40, 40))
        im.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
        im.setLayers([states_inset]); im.setKeepLayerSet(True)
        im.setExtent(QgsRectangle(67.5, 6.0, 98.0, 37.5))
        im.setBackgroundColor(QColor(BG)); im.setFrameEnabled(True); im.setFrameStrokeColor(QColor(EDGE))
        ov = QgsLayoutItemMapOverview("extent", im); ov.setLinkedMap(m)
        ov.setFrameSymbol(fill(GOLD, 0.0, "solid", GOLD, 0.4)); im.overviews().addOverview(ov)
        layout.addLayoutItem(im)
        add_label(layout, "LOCATOR · INDIA", PX + 38, 145, 40, 4, MONO, 5.5, MUTED)

    sb = QgsLayoutItemScaleBar(layout)
    sb.setStyle("Single Box"); sb.setLinkedMap(m)
    sb.applyDefaultSize(Qgis.DistanceUnit.Kilometers if hasattr(Qgis, "DistanceUnit") else QgsUnitTypes.DistanceKilometers)
    sb.setUnits(Qgis.DistanceUnit.Kilometers if hasattr(Qgis, "DistanceUnit") else QgsUnitTypes.DistanceKilometers); sb.setUnitLabel("km")
    sb.setSegmentSizeMode(Qgis.ScaleBarSegmentSizeMode.Fixed) if hasattr(Qgis, "ScaleBarSegmentSizeMode") else None
    sb.setUnitsPerSegment(scale_units); sb.setNumberOfSegments(2); sb.setNumberOfSegmentsLeft(0)
    sb.setHeight(1.8)
    sb.setTextFormat(text_format(MONO, 6, TEXT))
    fs = sb.fillSymbol().clone(); fs.setColor(QColor(TEXT)); sb.setFillSymbol(fs)
    afs = sb.alternateFillSymbol().clone(); afs.setColor(QColor(BG)); sb.setAlternateFillSymbol(afs)
    ls = sb.lineSymbol().clone(); ls.setColor(QColor(TEXT)); ls.setWidth(0.2); sb.setLineSymbol(ls)
    sb.attemptMove(QgsLayoutPoint(PX, 154)); sb.update()
    layout.addLayoutItem(sb)

    na = QgsLayoutItemPicture(layout)
    na.setPicturePath("/usr/share/qgis/svg/arrows/NorthArrow_11.svg")
    na.setSvgFillColor(QColor(TEXT)); na.setSvgStrokeColor(QColor(TEXT))
    na.setLinkedMap(m); na.setNorthMode(QgsLayoutItemPicture.GridNorth)
    na.attemptMove(QgsLayoutPoint(PX + 4, 166)); na.attemptResize(QgsLayoutSize(10, 14))
    layout.addLayoutItem(na)

    add_label(layout, "WGS 84 / UTM zone 43N (EPSG:32643)\nGraticule: WGS 84 degrees", PX, 183, 36, 8, MONO, 5.2, MUTED)
    add_label(layout, sources, PX, 193, 78, 14, MONO, 5.0, MUTED)
    LAYOUTS.append((num, key, layout))
    print('layout built', num, flush=True)
    project.layoutManager().addLayout(layout)
    return layout


LAYOUTS = []
GUJ = (68.1, 20.05, 74.55, 24.75)
SRC_STD = "Data: MoT 2026 · MoSPI ASI 2022-23 · © OpenStreetMap contributors (ODbL), 25 Nov 2026 extract · Basemap: Esri, HERE, Garmin, © OSM · QGIS 3.34"

build_layout(1, "m01_waste_generating_locations", "Hotspot map", "Where fabric waste is generated",
             "15 textile clusters (circle area ∝ tonnes/day) and the 41 industrial estates where waste is collected, on the OSM road network.",
             [clusters, sites, boundary, districts, roads], [clusters, sites, roads, districts], GUJ, SRC_STD)
build_layout(2, "m02_kernel_density_hotspots", "Kernel density", "Fabric waste density surface",
             "QGIS Heatmap (KDE): quartic kernel, 20 km radius, 1 km cells, weighted by estate waste (t/day), clipped to Gujarat.",
             [centres, boundary, districts, kde], [kde, centres], GUJ, SRC_STD)
build_layout(3, "m03_getis_ord_district_hotspots", "Spatial statistics", "Getis-Ord Gi* hot spots",
             "District totals of fabric waste; queen contiguity; z ≥ 1.65 / 1.96 / 2.58 marks 90 / 95 / 99% confidence.",
             [boundary, dist_gi], [dist_gi], GUJ, SRC_STD)
build_layout(4, "m04_top8_major_contributors", "Top contributors", "The eight largest contributors",
             "Clusters ranked by tonnes of fabric waste per day. Surat is a Ministry of Textiles field figure.",
             [clusters, boundary, districts, roads], [clusters], GUJ, SRC_STD,
             table={"layer": clusters, "sort": "rank", "max_rank": 8,
                    "columns": [("rank", "#", 6), ("short", "   Location", 42), ("waste_tpd", "t/day", 15), ("share_pct", "share %", 15)]})
build_layout(5, "m05_buffer_proximity_analysis", "Buffer analysis", "10 · 25 · 50 km reach of the top 8",
             "QGIS dissolved buffers around the top-8 clusters, clipped to the state; estates shown as white points.",
             [sites, clusters, rings[10], rings[25], rings[50], boundary, districts], [rings[10], rings[25], rings[50], sites], GUJ, SRC_STD)
build_layout(6, "m06_proposed_facilities", "Facility network", "Hubs and their road catchments",
             "QGIS Service Area (network analysis) on 64,211 OSM road segments: roads reachable within 25 and 50 km of each hub.",
             [hubs, seg, cps, kilns, svc[25], svc[50], boundary, districts], [hubs, seg, cps, kilns, svc[25], svc[50]], GUJ, SRC_STD)
build_layout(7, "m07_optimised_routes", "Routing", "Optimised routes on real roads",
             "Gold: QGIS shortest paths hub → cluster on the OSM network. Mint: OSRM milk-runs through each estate. Pink: residue to kilns.",
             [hubs, kilns, seg, netpaths, t1, t3, boundary, districts, roads], [hubs, seg, kilns, netpaths, t1, t3], GUJ, SRC_STD)
build_layout(8, "m08_baseline_to_panipat", "Status quo", "Today's 1,164 km haul to Panipat",
             "Road routes (OSRM, OpenStreetMap) from each Gujarat cluster to Panipat, Haryana, where most pre-consumer waste is recycled (MoT 2026).",
             [panipat, clusters, baseline, states], [baseline, clusters, panipat], (67.8, 19.9, 78.2, 31.6), SRC_STD,
             grid_deg=2.0, scale_units=100)
build_layout(9, "m09_surat_satellite", "Surat close-up", "Surat: where the waste is born",
             "Esri World Imagery with OSM industrial land use (gold outlines), the 8 Surat estates, the segregation unit, hub RH1 and the OSRM milk-run.",
             [hubs, seg, surat_sites, surat_t1, industrial], [hubs, seg, surat_sites, surat_t1, industrial], (72.74, 21.03, 73.04, 21.43), SRC_STD,
             grid_deg=0.1, scale_units=5, basemap=imagery)

build_layout(10, "m10_live_air_quality", "Live layer", "Air quality at the hotspots, now",
             f"PM2.5 for the current hour at the 15 clusters and 4 hubs, banded on CPCB National AQI breakpoints. Snapshot {OBSERVED.replace('T', ' ')} IST; the QGIS layer reloads hourly.",
             [live, boundary, districts, roads], [live], GUJ,
             "Live data: CAMS global composition forecast via Open-Meteo (model grid ≈ 40 km, not a ground monitor) · refreshed hourly into live/ by a scheduled task · © OpenStreetMap contributors · Basemap: Esri")

# ============================================================== 6. export + save
pdfs = []
for num, key, layout in LAYOUTS:
    ex = QgsLayoutExporter(layout)
    s_img = QgsLayoutExporter.ImageExportSettings(); s_img.dpi = 200
    r1 = ex.exportToImage(str(LAY / f"{key}.png"), s_img)
    s_pdf = QgsLayoutExporter.PdfExportSettings(); s_pdf.dpi = 200; s_pdf.rasterizeWholeImage = False
    r2 = ex.exportToPdf(str(LAY / f"{key}.pdf"), s_pdf)
    pdfs.append(str(LAY / f"{key}.pdf"))
    print(f"layout {num:02d} {key}: png={r1} pdf={r2}")
def export_bare(key, layers, ext4326, w_px=1800, h_px=1500, base=None):
    ms = QgsMapSettings()
    ms.setLayers(layers + (base or [hillshade, base_dark]))
    ms.setDestinationCrs(UTM)
    ms.setOutputSize(QSize(w_px, h_px)); ms.setOutputDpi(200)
    ms.setExtent(fit_extent(ext4326, w_px, h_px, pad=0.02))
    ms.setBackgroundColor(QColor(BG))
    ms.setFlag(Qgis.MapSettingsFlag.Antialiasing, True) if hasattr(Qgis, "MapSettingsFlag") else None
    job = QgsMapRendererParallelJob(ms); job.start(); job.waitForFinished()
    job.renderedImage().save(str(LAY / f"{key}.png"))
    print("bare map", key, [e.message for e in job.errors()][:2])


export_bare("bare_surat_satellite", [hubs, seg, surat_sites, surat_t1, industrial], (72.74, 21.03, 73.04, 21.43), base=[imagery])
export_bare("bare_live_air_quality", [live, boundary, districts, roads], GUJ)
subprocess.run(["pdfunite", *pdfs, str(LAY / "Gujarat_Fabric_Waste_Map_Book.pdf")], check=True)
for p in pdfs:
    os.remove(p)

project.writeEntryBool("Paths", "/Absolute", False)
project.setFileName(str(QDIR / "Gujarat_Fabric_Waste_GIS.qgz"))
ok = project.write()
print("project saved:", ok, project.fileName(), flush=True)
os._exit(0 if ok else 1)  # skip exitQgis(): its teardown segfaults when headless, after everything is written
