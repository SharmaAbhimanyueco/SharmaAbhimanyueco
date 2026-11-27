# GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning – Gujarat

A QGIS 3.34 project that maps where Gujarat's textile and fabric waste is generated, ranks the top 8 contributing
locations, and designs a network of collection points, segregation units, recycling hubs and road-network routes.
It is built on **Government of India data** and the **OpenStreetMap road network**, and carries a **live layer**:
air quality at every cluster and hub, refreshed every hour.

**Open it:** `qgis/Gujarat_Fabric_Waste_GIS.qgz` in QGIS 3.34 or later · **Maps:** `qgis/layouts/Gujarat_Fabric_Waste_Map_Book.pdf`
· **Deck:** `presentation/Gujarat_Fabric_Waste_GIS_Project.pptx` · **Live data:** `live/air_quality_latest.geojson`

## Headline results

| Result | Value | Status |
|---|---|---|
| Gujarat pre-consumer textile waste | **925 t/day** (338 kt/yr) | DERIVED: MoT 2026 national stage-wise waste × ASI 2022-23 Gujarat output share |
| Surat cluster | **762 t/day**, 90% polyester (82% of the state) | OFFICIAL: Ministry of Textiles 2026, p.37 |
| India's pre-consumer waste already recycled | 97% (58% upcycled, 39% downcycled) | OFFICIAL: MoT 2026, p.16 |
| Today's average haul, Gujarat → Panipat | 1,164 road-km | DERIVED: OSRM on OpenStreetMap |
| Top 8 share of waste | 96.3% | DERIVED / MODELLED split |
| Waste within 25 km of the top 8 | 91% | analysis |
| Recommended hubs (road-network p-median) | 4: Sachin–Palsana (1,000 t/day), Changodar–Bavla (120), Anjar–Gandhidham (30), Shapar–Veraval (30) | analysis |
| Haulage vs status quo | −97% tonne-km | analysis |

**Top 8 contributors (t/day):** 1 Surat 762 · 2 Ahmedabad 53.5 · 3 Kutch (Anjar) 22.0 · 4 Vapi–Valsad 12.6 ·
5 Bharuch–Ankleshwar 12.5 · 6 Rajkot 11.5 · 7 Jetpur 9.0 · 8 Kalol–Gandhinagar 8.3.

## Data status: what is official and what is not

Every table carries a status: **OFFICIAL** (printed by a Government of India body), **DERIVED** (arithmetic on official
figures only) or **MODELLED** (our allocation where nothing is published).

| Source | Used for | Status |
|---|---|---|
| Ministry of Textiles (2026), *Mapping of Textile Waste Value Chain in India*. The PDF is in `data/official/` | National waste by stage (Fig. 5), Surat 762 t/day, cluster practices | OFFICIAL |
| MoSPI, *Annual Survey of Industries 2022-23*, Vol. I | Gujarat NIC 131/139/141 factories, workers, output → 24.3% / 4.4% shares | OFFICIAL |
| OpenStreetMap Gujarat extract (download.openstreetmap.fr, 25 Nov 2026, md5-checked) | 64,211 road segments (motorway–tertiary) and 2,622 industrial land-use polygons in `qgis/data/osm_gujarat.gpkg`; QGIS network analysis | OPEN |
| OpenStreetMap via OSRM | Road distances, drive times, route geometry (cached in `data/processed/osrm_cache.json`) | OPEN |
| Esri World Dark Gray Base, World Hillshade, World Imagery | Basemaps in the QGIS layouts | OPEN (attribution) |
| Air quality, hourly (CAMS via Open-Meteo) | PM2.5 / PM10 / NO₂ / CO / US AQI at 15 clusters + 4 hubs → `live/` | LIVE |
| District boundaries | 34 districts of Gujarat | OPEN |
| Non-Surat cluster split, estate coordinates, candidate hub sites | `data/raw/*.csv` | MODELLED. Verify first (Phase 1) |

Page-referenced facts are in `data/official/official_cluster_facts.csv`, and the full register is in
`data/official/sources_register.csv`. Not used: GPCB unit returns and Udyam NIC-coded district counts are not public
(dcmsme.gov.in was unreachable). These are listed as Phase-1 data requests.

## QGIS project

`qgis/build_qgis_project.py` runs headless (PyQGIS, QGIS 3.34 LTR) and produces everything in `qgis/`:

| QGIS Processing algorithm | Output |
|---|---|
| `native:dissolve` | Gujarat boundary from 34 districts |
| `qgis:heatmapkerneldensityestimation` + `gdal:cliprasterbymasklayer` | `processing/kde_fabric_waste_density.tif` (quartic kernel, 20 km radius, 1 km cells, weight = estate t/day) |
| `native:buffer` (dissolved) + `native:clip` | `processing/buffer_{10,25,50}km_top8.gpkg` |
| `native:serviceareafromlayer` on OSM roads | `processing/service_area_{25,50}km_roads.gpkg` (road-network catchments of the 4 hubs) |
| `native:shortestpathpointtolayer` on OSM roads | `processing/network_shortest_paths.gpkg` + `network_validation_qgis_vs_osrm.csv` (QGIS and OSRM route lengths agree within 6.6% on average) |

Ten print layouts (A4 landscape; legend, scale bar, north arrow, WGS 84 graticule with zebra frame, India locator inset,
sources and CRS note) are exported to `qgis/layouts/*.png` (200 dpi) and merged into
`qgis/layouts/Gujarat_Fabric_Waste_Map_Book.pdf`:
01 generating locations · 02 kernel density · 03 Getis-Ord Gi\* · 04 top 8 (with attribute table) · 05 buffers ·
06 hubs and road catchments · 07 optimised routes · 08 status quo to Panipat · 09 Surat satellite close-up · 10 live air quality.
The `.qgz` keeps relative paths, groups layers (Live data, Proposed network, QGIS processing outputs, Analysis layers,
OpenStreetMap, Context, Basemaps) and stores all ten layouts.

## Live data

A scheduled task ("Gujarat fabric waste · live air quality", hourly at :19 UTC) wakes a small worker session
("Gujarat fabric waste · live air-quality worker", which has push access to this branch). The worker runs
`live/update_air_quality.py` and pushes `live/air_quality_latest.geojson` and `live/air_quality_history.csv`. The QGIS layer
"LIVE · PM2.5 now" reads the file straight from GitHub and reloads every hour while the project is open. The values come
from the CAMS atmospheric model (≈ 40 km grid), not CPCB ground monitors; PM2.5 is banded on CPCB National AQI
breakpoints. Pause or delete the task from claude.ai → Scheduled tasks. Details: `live/README.md`.

## Folder structure

```
gujarat-fabric-waste-gis/
├── data/
│   ├── official/      Government sources: MoT 2026 PDF, ASI extracts, stage-wise waste, facts with page refs
│   ├── raw/           boundaries, cluster activity profiles, 41 estates, candidate hub & kiln sites
│   └── processed/     GeoJSON layers ready for QGIS + OSRM cache
├── analysis/run_analysis.py     estimate, ranking, Gi*, p-median, OSRM routing, tables (Python mirror)
├── qgis/
│   ├── Gujarat_Fabric_Waste_GIS.qgz   QGIS project (10 layouts, styled layers, relative paths)
│   ├── build_qgis_project.py          PyQGIS pipeline (processing + layouts + export)
│   ├── data/osm_gujarat.gpkg          OSM roads + industrial land use for Gujarat
│   ├── processing/                    QGIS processing outputs (KDE raster, buffers, service areas, shortest paths)
│   └── layouts/                       10 map plates (PNG), map-only renders, PDF map book
├── live/                update_air_quality.py, air_quality_latest.geojson, air_quality_history.csv (hourly)
├── outputs/
│   ├── maps/          m01–m08 matplotlib maps from the Python mirror
│   ├── charts/        report charts
│   └── tables/        t0–t9 CSV results
├── presentation/
│   ├── Gujarat_Fabric_Waste_GIS_Project.pptx     17-slide deck: fonts embedded, animated, full speaker notes
│   ├── fallback_no_embedded_fonts.pptx           same deck without embedded fonts (install presentation/fonts/)
│   ├── fonts/                                    Instrument Serif, Atkinson Hyperlegible, IBM Plex Mono (SIL OFL)
│   ├── build_deck.js · postprocess.py · build.sh deck generator, animation and font post-processor
│   └── animations.json                           per-slide build order
└── docs/
    ├── PRESENTER_GUIDE.md   how to present: setup, clicks, script, Q&A
    └── qgis_workflow.md     step-by-step QGIS replication
```

## Method

1. **Waste base.** Gujarat = 1,056 kt (national spinning + yarn + fabric waste) × 24.3% + 1,850 kt (garmenting) × 4.4%,
   which gives 338 kt/yr ≈ 925 t/day. Surat = 762 t/day (MoT). The remaining 163 t/day is split across 14 clusters by activity mix.
2. **Ranking.** Clusters are ranked by tonnes per day. A secondary priority index (FWHI) is in `t1_cluster_ranking.csv`.
3. **Kernel density.** QGIS heatmap: quartic kernel, 20 km radius, 1 km cells, weighted by waste at each estate (the Python mirror uses a Gaussian kernel).
4. **Getis-Ord Gi\*.** Run on district totals with queen contiguity.
5. **Buffers.** 10, 25 and 50 km around the top 8.
6. **p-median.** Exhaustive search over 10 candidate GIDC sites using OSRM road distances. k = 4 is the elbow (the next hub saves less than 15%).
7. **Routing.** Tier 1 is a TSP milk-run (nearest neighbour + 2-opt) on road distances. Tier 2 is the trunk from cluster to hub.
   Tier 3 takes the 3% residue to cement kilns. The baseline is every cluster trucking to Panipat. QGIS shortest paths on the
   OSM graph cross-check the OSRM distances (`qgis/processing/network_validation_qgis_vs_osrm.csv`).

## Presenting

`docs/PRESENTER_GUIDE.md` has the setup (fonts, presenter view, room), a slide-by-slide script with `[CLICK]` cues
and timings, likely questions, and the numbers to remember. The same notes are in each slide's notes pane.

## Rebuild

```bash
pip install geopandas matplotlib pandas numpy shapely requests fonttools pillow
sudo apt install qgis python3-qgis gdal-bin poppler-utils      # QGIS 3.34 LTR (Ubuntu 24.04)
npm install pptxgenjs react react-dom react-icons sharp
APPLY_THEME=/path/to/apply_theme.js presentation/build.sh
```

## Next steps (Phase 1)
- [ ] GPCB unit-level waste returns and Udyam NIC-13/14 district extracts, to replace the MODELLED split
- [ ] Field audit of 20–30 units
- [ ] Geocode every unit (point layer) and land check of the four hub sites
- [ ] VRP with time windows and vehicle capacity; cost-benefit per facility
