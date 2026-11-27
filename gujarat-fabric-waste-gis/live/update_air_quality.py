"""
Live air-quality layer for the Gujarat fabric-waste GIS.

Fetches the current hour's PM2.5, PM10 and US AQI (CAMS model, served by Open-Meteo, no key needed)
at the 15 textile clusters and the recycling hubs, then writes:
  live/air_quality_latest.geojson   one point per location, read by the QGIS project ("Live air quality")
  live/air_quality_history.csv      every fetch appended, for trends

Why air quality: the Ministry of Textiles (2026) and GPCB note that unsorted fabric waste ("chindi")
is often burned in boilers or dumped and set alight, so PM2.5 around the clusters is the most direct
live signal of the problem this project addresses.

Run:  python live/update_air_quality.py      (run hourly by a scheduled task; see live/README.md)
"""
from __future__ import annotations

import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "live"
API = "https://air-quality-api.open-meteo.com/v1/air-quality"
VARS = ["pm2_5", "pm10", "us_aqi", "nitrogen_dioxide", "carbon_monoxide"]

# CPCB National AQI breakpoints for PM2.5 (µg/m³, 24-h basis; applied here to the hourly value as an indicator)
NAQI_PM25 = [(30, "Good"), (60, "Satisfactory"), (90, "Moderately polluted"), (120, "Poor"), (250, "Very poor"), (1e9, "Severe")]


def naqi_band(pm25):
    if pm25 is None:
        return None
    return next(label for limit, label in NAQI_PM25 if pm25 <= limit)


def locations():
    pts = []
    gj = json.loads((ROOT / "data/processed/clusters_ranked.geojson").read_text())
    for f in gj["features"]:
        p = f["properties"]
        lon, lat = f["geometry"]["coordinates"]
        pts.append({"id": p["cluster_id"], "name": p["short"], "kind": "Textile cluster", "rank": p["rank"],
                    "waste_tpd": p["waste_tpd"], "lat": lat, "lon": lon})
    with open(ROOT / "outputs/tables/t5_proposed_recycling_hubs.csv") as fh:
        for r in csv.DictReader(fh):
            pts.append({"id": r["hub_no"], "name": r["site"], "kind": "Recycling hub", "rank": None,
                        "waste_tpd": float(r["assigned_tpd"]), "lat": float(r["lat"]), "lon": float(r["lon"])})
    return pts


def fetch(pts):
    params = {"latitude": ",".join(f"{p['lat']:.4f}" for p in pts), "longitude": ",".join(f"{p['lon']:.4f}" for p in pts),
              "current": ",".join(VARS), "timezone": "Asia/Kolkata"}
    for attempt in range(4):
        try:
            r = requests.get(API, params=params, timeout=60)
            if r.status_code == 200:
                data = r.json()
                return data if isinstance(data, list) else [data]
            print(f"attempt {attempt + 1}: HTTP {r.status_code} {r.text[:200]}", file=sys.stderr)
        except requests.RequestException as e:
            print(f"attempt {attempt + 1}: {e}", file=sys.stderr)
        time.sleep(5 * (attempt + 1))
    raise SystemExit("Open-Meteo air-quality API unavailable; nothing written")


def main():
    pts = locations()
    res = fetch(pts)
    fetched = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    feats, rows = [], []
    for p, r in zip(pts, res):
        cur = r.get("current", {})
        props = {**{k: p[k] for k in ("id", "name", "kind", "rank", "waste_tpd")},
                 **{k: cur.get(k) for k in VARS},
                 "naqi_pm25_band": naqi_band(cur.get("pm2_5")),
                 "observed_local": cur.get("time"), "fetched_utc": fetched,
                 "grid_lat": r.get("latitude"), "grid_lon": r.get("longitude"),
                 "source": "CAMS global atmospheric composition forecast via Open-Meteo (model, not a ground station)"}
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]}, "properties": props})
        rows.append([fetched, cur.get("time"), p["id"], p["name"], p["kind"], cur.get("pm2_5"), cur.get("pm10"), cur.get("us_aqi"),
                     naqi_band(cur.get("pm2_5"))])
    fc = {"type": "FeatureCollection", "name": "air_quality_latest", "fetched_utc": fetched,
          "observed_local": feats[0]["properties"]["observed_local"], "features": feats}
    (LIVE / "air_quality_latest.geojson").write_text(json.dumps(fc, ensure_ascii=False, indent=1))
    hist = LIVE / "air_quality_history.csv"
    new = not hist.exists()
    with open(hist, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["fetched_utc", "observed_local", "id", "name", "kind", "pm2_5", "pm10", "us_aqi", "naqi_pm25_band"])
        w.writerows(rows)
    worst = max(feats, key=lambda f: f["properties"]["pm2_5"] or 0)["properties"]
    print(f"{fetched}: {len(feats)} locations; observed {fc['observed_local']} IST; "
          f"worst PM2.5 {worst['pm2_5']} µg/m³ at {worst['name']} ({worst['naqi_pm25_band']})")


if __name__ == "__main__":
    main()
