# GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning – Gujarat

A GIS decision-support project (QGIS + Python mirror) that maps where Gujarat's textile and fabric
waste is generated, ranks the top 5–8 contributing locations, and proposes a network of
collection points, segregation units, recycling hubs and optimised transport routes.

> **Status: planning stage.** Production volumes and estate locations in `data/raw/` are
> **indicative estimates** compiled for the proposal. Final figures must come from GPCB, DIC,
> MSME Udyam and Textile Commissioner records plus a field waste audit. Everything in
> `outputs/` and the deck regenerates from `data/raw/` with one command.

## Headline results (preliminary)

| Metric | Value |
|---|---|
| Estimated fabric waste | **573 t/day ≈ 1.72 lakh t/yr** (15 clusters, 41 estates) |
| Top-2 (Surat, Ahmedabad) | 53% of state waste |
| Top-8 share | 85% |
| Waste within 10 / 25 / 50 km of top-8 | 52% / 79% / 91% |
| Recommended hubs (p-median elbow) | 4 – Sachin-Palsana (Surat), Changodar-Bavla (Ahmedabad), Anjar (Kutch), Shapar (Rajkot) |
| Avg haul distance | 182 km (1 hub) → **40 km** (4 hubs), −78% |

**Top 8 contributors (Fabric Waste Hotspot Index):** 1 Surat · 2 Ahmedabad · 3 Jetpur ·
4 Vapi–Valsad · 5 Navsari–Bardoli · 6 Bharuch–Ankleshwar · 7 Rajkot · 8 Kutch (Anjar–Gandhidham).

## Folder structure

```
gujarat-fabric-waste-gis/
├── data/
│   ├── raw/                     inputs (edit these)
│   │   ├── gujarat_districts.geojson   34 district boundaries
│   │   ├── textile_clusters.csv        15 clusters: activity throughput, units, recycling capacity
│   │   ├── sub_sites.csv               41 industrial estates with share of cluster waste
│   │   └── candidate_facilities.csv    8 candidate hub sites + 3 cement-kiln co-processors
│   └── processed/               GeoJSON layers ready for QGIS
├── analysis/run_analysis.py     full pipeline (estimate → index → KDE → Gi* → buffers → p-median → routing → maps)
├── outputs/
│   ├── maps/                    m01–m07 thematic maps (PNG, 200 dpi)
│   ├── charts/                  ranking, activity mix, p-median elbow
│   └── tables/                  t0–t8 CSV results
├── presentation/
│   ├── Gujarat_Fabric_Waste_GIS_Project.pptx   17-slide project deck
│   └── build_deck.js                            deck generator (reads outputs/)
└── docs/qgis_workflow.md        step-by-step QGIS replication
```

## Methodology

1. **Waste estimate** – `waste_tpd = Σ throughput(activity) × factor`; factors: spinning 6%, weaving 2%, processing 3.5%, garmenting 15%.
2. **Fabric Waste Hotspot Index (0–100)** – 60% waste volume, 15% unit count (log), 15% hard-to-recycle (dyed/printed) share, 10% recycling-capacity gap.
3. **Kernel density** – Gaussian, 25 km bandwidth, 3 km grid, weighted by estate waste.
4. **Getis-Ord Gi\*** – district totals, queen contiguity.
5. **Buffer / proximity** – 10/25/50 km rings around top-8; cluster→hub distance matrix.
6. **Location-allocation** – exhaustive p-median over 8 candidate hubs, k = 1…6; k = 4 chosen at the elbow.
7. **Routing** – Tier 1 milk-runs (nearest-neighbour + 2-opt TSP), Tier 2 trunk to hub, Tier 3 residue (~15%) to cement kiln. Road km = 1.3 × straight-line at this stage; Phase 2 uses OSM network routing.

## Run

```bash
pip install geopandas matplotlib pandas numpy shapely
python analysis/run_analysis.py                 # regenerates data/processed + outputs/

npm install pptxgenjs react react-dom react-icons sharp
node presentation/build_deck.js                 # rebuilds the deck (set APPLY_THEME to the pptx skill's apply_theme.js, optional)
```

## Pending (final phase)

- [ ] Replace indicative throughput with GPCB consent / DIC / Udyam unit data
- [ ] Field audit of 20–30 units to calibrate waste factors
- [ ] Geocode actual unit locations (point layer) instead of estate centroids
- [ ] OSM road network routing (QNEAT3 / ORS Tools), VRP with vehicle capacity & time windows
- [ ] Final print layouts in QGIS Layout Manager; web map (qgis2web)
