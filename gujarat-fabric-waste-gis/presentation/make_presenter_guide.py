"""Writes docs/PRESENTER_GUIDE.md from the deck's speaker notes and animation plan.
Run after building the deck:  python presentation/make_presenter_guide.py"""
import json
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
deck = Presentation(ROOT / "presentation/Gujarat_Fabric_Waste_GIS_Project.pptx")
anim = json.loads((ROOT / "presentation/animations.json").read_text())
live = json.loads((ROOT / "live/air_quality_latest.geojson").read_text())
summary = {r.split(",")[0]: r.split(",")[1] for r in (ROOT / "outputs/tables/t0_summary.csv").read_text().splitlines()[1:]}

out = [
    "# Presenter guide — GIS Fabric Waste Hotspots, Gujarat", "",
    "**Length:** 17 slides, about 15–16 minutes plus questions. **Deck:** `presentation/Gujarat_Fabric_Waste_GIS_Project.pptx`.", "",
    "## Before you present", "",
    "1. **Fonts.** The deck uses *Instrument Serif* (headlines), *Atkinson Hyperlegible* (body — designed for readability) and "
    "*IBM Plex Mono* (labels and numbers). They are embedded in the .pptx. If a machine still shows a fallback font, install the "
    "seven files in `presentation/fonts/` and reopen, or use `presentation/fallback_no_embedded_fonts.pptx` after installing them. "
    "Google Slides has all three fonts by name.",
    "2. **Presenter view.** Slide Show → *Use Presenter View*. Each slide's notes pane has the script with `[CLICK]` cues.",
    "3. **Animations.** Structure builds on its own (\"after previous\"); key reveals wait for a click. Clicks per slide are listed below.",
    "4. **Maps.** Slides 7–15 show QGIS 3.34 print layouts (legend, scale bar, north arrow, lat/long grid, India locator). "
    "The full-resolution plates and the PDF map book are in `qgis/layouts/`; open `qgis/Gujarat_Fabric_Waste_GIS.qgz` in QGIS "
    "if someone asks to see the GIS itself.",
    "5. **Live layer.** Slides 16–17 show an air-quality snapshot from build time "
    f"({live['observed_local'].replace('T', ' ')} IST). The real layer refreshes hourly: open the QGIS project or "
    "`live/air_quality_latest.geojson` on GitHub just before you present to quote the current value.",
    "6. **Room.** The deck is dark (indigo). It reads best with lights dimmed by half. Stand on the left; maps sit on the left.",
    "7. **Colour code** (explain on slide 2 and 4): green OFFICIAL · gold DERIVED · blue OPEN data · orange LIVE · pink MODELLED.", "",
    "## Slide-by-slide", "",
]
for i, s in enumerate(deck.slides, 1):
    title = next((sh.text_frame.text for sh in s.placeholders if sh.placeholder_format.idx == 0), "")
    clicks = sum(1 for st in anim[str(i)]["steps"] if st["trigger"] == "click")
    out += [f"### {i}. {title}", f"*Clicks on this slide: {clicks}*", "", s.notes_slide.notes_text_frame.text.strip(), ""]
out += [
    "## Key numbers to memorise", "",
    "| Number | Meaning | Status |", "|---|---|---|",
    "| 925 t/day | Gujarat pre-consumer textile waste (338 kt/yr) | Derived: MoT 2026 × ASI 2022-23 |",
    "| 762 t/day | Surat cluster, 90% polyester (82% of the state) | Official: MoT 2026 p.37 |",
    "| 97% | India's pre-consumer waste already recycled (58% up / 39% down) | Official: MoT 2026 p.16 |",
    f"| {int(float(summary['baseline_avg_km_to_panipat'])):,} km | Average road distance Gujarat → Panipat | Derived: OSRM |",
    f"| {summary['top8_share_pct']}% | Share of waste from the top 8 | Derived |",
    f"| {summary['buffer25_pct']}% | Waste within 25 km of the top 8 | QGIS buffers |",
    "| 4 hubs | Sachin–Palsana, Changodar–Bavla, Anjar–Gandhidham, Shapar–Veraval | Road-distance p-median |",
    f"| −{round(float(summary['tonne_km_reduction_pct']))}% | Tonne-km vs trucking everything to Panipat | Derived: OSRM + QGIS network |",
    "| hourly | Live PM2.5 / AQI at 15 clusters + 4 hubs (CAMS via Open-Meteo) | Live |", "",
]
(ROOT / "docs/PRESENTER_GUIDE.md").write_text("\n".join(out))
print("wrote docs/PRESENTER_GUIDE.md,", len(out), "lines")
