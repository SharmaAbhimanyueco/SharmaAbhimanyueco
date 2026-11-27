# Live data

`air_quality_latest.geojson` is refreshed **every hour** (at :19 UTC): a scheduled task wakes the worker session
"Gujarat fabric waste · live air-quality worker", which runs `python live/update_air_quality.py` and pushes the
result to this branch with a commit named "Live air quality: <time> IST".

| File | What it holds |
|---|---|
| `air_quality_latest.geojson` | Current-hour PM2.5, PM10, NO₂, CO and US AQI at the 15 textile clusters and 4 recycling hubs, plus a CPCB National AQI band for PM2.5 |
| `air_quality_history.csv` | Every hourly fetch appended, for trend charts |

**Source:** CAMS global atmospheric-composition forecast, served by the Open-Meteo Air Quality API (no key).
It is model data on a grid of roughly 40 km, so neighbouring clusters can share a value; it is not a CPCB ground
monitor. PM2.5 bands use CPCB National AQI breakpoints (24-hour basis) applied to the hourly value as an indicator.

**Why air quality:** unsorted fabric waste ("chindi") is often burned in boilers or dumped and set alight
(GPCB / NGT action-taken reports; MoT 2026), so PM2.5 near the clusters is the most direct live signal of the
problem this project addresses.

**In QGIS:** the layer "LIVE · PM2.5 now" in `qgis/Gujarat_Fabric_Waste_GIS.qgz` reads this file from GitHub
and reloads it every hour while the project is open.

**Pause or stop the feed:** claude.ai → Scheduled tasks → "Gujarat fabric waste · live air quality" (pause or delete it);
the worker session can then be archived.
