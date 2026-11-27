# GIS-Based Fabric Waste Hotspot Identification & Optimal Waste Management Planning – Gujarat

A GIS project (QGIS + a scripted Python mirror) that maps where Gujarat's textile and fabric waste is generated, ranks the
top 8 contributing locations, and designs a network of collection points, segregation units, recycling hubs and
road-network routes. It is built on **Government of India data**.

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
| OpenStreetMap via OSRM | Road distances, drive times, route geometry (cached in `data/processed/osrm_cache.json`) | OPEN |
| District boundaries | 34 districts of Gujarat | OPEN |
| Non-Surat cluster split, estate coordinates, candidate hub sites | `data/raw/*.csv` | MODELLED. Verify first (Phase 1) |

Page-referenced facts are in `data/official/official_cluster_facts.csv`, and the full register is in
`data/official/sources_register.csv`. Not used: GPCB unit returns and Udyam NIC-coded district counts are not public
(dcmsme.gov.in was unreachable). These are listed as Phase-1 data requests.

## Folder structure

```
gujarat-fabric-waste-gis/
├── data/
│   ├── official/      Government sources: MoT 2026 PDF, ASI extracts, stage-wise waste, facts with page refs
│   ├── raw/           boundaries, cluster activity profiles, 41 estates, candidate hub & kiln sites
│   └── processed/     GeoJSON layers ready for QGIS + OSRM cache
├── analysis/run_analysis.py     full pipeline
├── outputs/
│   ├── maps/          m01–m08 thematic maps (200 dpi); maps/slide/ = title-free versions for the deck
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
3. **Kernel density.** Gaussian kernel, 20 km bandwidth, 2.5 km cells, weighted by waste at each estate.
4. **Getis-Ord Gi\*.** Run on district totals with queen contiguity.
5. **Buffers.** 10, 25 and 50 km around the top 8.
6. **p-median.** Exhaustive search over 10 candidate GIDC sites using OSRM road distances. k = 4 is the elbow (the next hub saves less than 15%).
7. **Routing.** Tier 1 is a TSP milk-run (nearest neighbour + 2-opt) on road distances. Tier 2 is the trunk from cluster to hub.
   Tier 3 takes the 3% residue to cement kilns. The baseline is every cluster trucking to Panipat.

## Rebuild

```bash
pip install geopandas matplotlib pandas numpy shapely requests fonttools pillow
npm install pptxgenjs react react-dom react-icons sharp
APPLY_THEME=/path/to/apply_theme.js presentation/build.sh
```

## Next steps (Phase 1)
- [ ] GPCB unit-level waste returns and Udyam NIC-13/14 district extracts, to replace the MODELLED split
- [ ] Field audit of 20–30 units
- [ ] Geocode every unit (point layer) and land check of the four hub sites
- [ ] VRP with time windows and vehicle capacity; cost-benefit per facility
