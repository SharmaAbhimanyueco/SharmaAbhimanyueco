# QGIS workflow (replicating `analysis/run_analysis.py`)

QGIS 3.34 LTR or later. Project CRS: **EPSG:32643 (WGS 84 / UTM 43N)**.

## 0. Load data
1. Layer › Add Vector Layer › `data/raw/gujarat_districts.geojson`
2. Layer › Add Delimited Text Layer › `textile_clusters.csv`, `sub_sites.csv`, `candidate_facilities.csv` (X = lon, Y = lat, EPSG:4326)
3. Reproject all to EPSG:32643 (Processing › Reproject Layer). Run *Fix Geometries* on districts.

## 1. Waste estimate
Use `outputs/tables/t1_cluster_ranking.csv` (field `waste_tpd`). Surat = 762 t/day (MoT 2026, official); the other
clusters share the remaining 163 t/day of the derived Gujarat total (see README › Method).
Join to sub-sites (Join attributes by field value on `cluster_id`) and compute `site_waste_tpd = share * waste_tpd`.

## 2. Top-8 ranking (sort by waste_tpd) and optional priority index
Field Calculator using `scale_linear()` for min-max normalisation:
```
FWHI = 100*(0.70*scale_linear(sqrt("waste_tpd"), ...min, ...max, 0, 1)
          + 0.20*hard_share_norm + 0.10*recycling_gap_norm)
```
Sort descending; style with Graduated symbology; label `rank`.

## 3. Kernel density
Processing › Interpolation › **Heatmap (Kernel Density Estimation)** – input `sub_sites`, radius 75 000 m (≈3σ of 25 km), pixel 3000 m, weight `site_waste_tpd`, kernel *Quartic* or *Triweight*. Clip by Gujarat mask.

## 4. Getis-Ord Gi*
Plugin **Hotspot Analysis** (requires PySAL). Aggregate waste to districts first (*Join attributes by location (summary)*, sum of `waste_tpd`). Run with queen contiguity; classify z at ±1.65 / 1.96 / 2.58.

## 5. Buffer & proximity
- Vector › Geoprocessing › **Buffer** 10 / 25 / 50 km around top-8 (dissolve).
- *Join attributes by location (summary)* to sum waste inside each ring.
- Vector › Analysis › **Distance Matrix** clusters → candidate hubs.

## 6. Location-allocation
Use the exported `outputs/tables/t4_pmedian_location_allocation.csv`, or the *Location Allocation* / *QNEAT3 OD-matrix* + Field Calculator to evaluate combinations on network distance.

## 7. Routing
- Download OSM roads (QuickOSM: `highway` in motorway, trunk, primary, secondary).
- **QNEAT3** or **ORS Tools** › Shortest Path (point to point / layer to point) for Tier-2 trunks.
- Tier-1 milk-runs: ORS Tools › *Optimization* (VROOM) with vehicle capacity 10 t.
- Network Analysis › **Service Area** (from hubs) 30 / 60 / 90 min.

## 8. Layouts
Project › New Print Layout per map (m01–m07): map, legend, north arrow, scale bar, title, data note. Export at 300 dpi.
