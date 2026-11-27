# QGIS workflow

Everything below is automated in `qgis/build_qgis_project.py` (PyQGIS, QGIS 3.34 LTR). This page lists the same steps
for anyone who wants to repeat or extend them by hand in the QGIS desktop app.

## Open the finished project

1. Install QGIS 3.34 LTR or later.
2. Open `qgis/Gujarat_Fabric_Waste_GIS.qgz` (paths are relative, so keep the repository folder structure).
3. Project › Layouts lists the ten map layouts. The layer panel is grouped: **Live data**, **Proposed network**,
   **QGIS processing outputs**, **Analysis layers**, **OpenStreetMap**, **Context**, **Basemaps (Esri)**.
4. The **LIVE · PM2.5 now** layer reads `live/air_quality_latest.geojson` from GitHub and reloads every hour while the
   project is open (Layer Properties › Rendering › Refresh layer at interval).

Project CRS: **EPSG:32643 (WGS 84 / UTM 43N)**. Basemaps are Esri XYZ tiles and need an internet connection.

## Rebuild from scratch

```bash
QT_QPA_PLATFORM=offscreen python3.12 qgis/build_qgis_project.py              # full run (network analysis ≈ 5 min)
REUSE_NETWORK=1 QT_QPA_PLATFORM=offscreen python3.12 qgis/build_qgis_project.py   # reuse saved network outputs
```

## Steps and the Processing algorithms behind them

| Step | QGIS tool (Processing id) | Settings | Output |
|---|---|---|---|
| Road network | `ogr2ogr` from the OSM Gujarat extract | highway = motorway … tertiary; landuse = industrial | `qgis/data/osm_gujarat.gpkg` |
| State boundary | Dissolve (`native:dissolve`) | all 34 districts | `processing/gujarat_boundary.gpkg` |
| Density | Heatmap (Kernel Density Estimation) (`qgis:heatmapkerneldensityestimation`) | quartic kernel, radius 20 000 m, pixel 1 000 m, weight `site_waste_tpd` | `processing/kde_raw.tif` |
| Clip density | Clip raster by mask layer (`gdal:cliprasterbymasklayer`) | mask = boundary (UTM), nodata 0 | `processing/kde_fabric_waste_density.tif` |
| Buffers | Buffer (`native:buffer`, dissolved) + Clip (`native:clip`) | 10 / 25 / 50 km around rank ≤ 8 | `processing/buffer_*km_top8.gpkg` |
| Catchments | Service area (from layer) (`native:serviceareafromlayer`) | shortest distance, 25 / 50 km, tolerance 25 m, both directions | `processing/service_area_*km_roads.gpkg` |
| Trunk routes | Shortest path (point to layer) (`native:shortestpathpointtolayer`) | from each hub to its assigned clusters | `processing/network_shortest_paths.gpkg` |
| Route check | compare QGIS path cost with OSRM road distance | | `processing/network_validation_qgis_vs_osrm.csv` |

Getis-Ord Gi\*, the p-median facility choice and the OSRM milk-runs come from `analysis/run_analysis.py`
(`data/processed/*.geojson`). In the desktop app, Gi\* can be repeated with the *Hotspot Analysis* plugin
(queen contiguity on `districts_gi.geojson`, field `waste_tpd`).

## Layout design

Every layout is A4 landscape with the same parts, so the ten maps read as one series:
map frame with a WGS 84 graticule (zebra frame, degree labels), kicker, title and subtitle, legend, scale bar (km),
north arrow, India locator inset with the map extent in gold, CRS note and sources. Fonts: Instrument Serif (titles),
Atkinson Hyperlegible (labels), IBM Plex Mono (data and notes), installed from `presentation/fonts/`.
