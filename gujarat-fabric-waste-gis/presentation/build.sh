#!/usr/bin/env bash
# Rebuild everything: analysis -> QGIS project + layouts -> deck -> animations + embedded fonts
# Needs: python (geopandas, matplotlib, requests, fonttools), QGIS 3.34 with python3.12 bindings (apt: qgis python3-qgis gdal-bin),
#        node (pptxgenjs, react, react-dom, react-icons, sharp), poppler-utils (pdfunite)
# APPLY_THEME must point to apply_theme.js from the pptx skill (writes theme colours into the deck).
set -euo pipefail
cd "$(dirname "$0")/.."
python analysis/run_analysis.py                       # tables, processed layers, report charts, matplotlib maps
python live/update_air_quality.py                     # latest live air-quality snapshot (also runs hourly as a scheduled task)
QT_QPA_PLATFORM=offscreen python3.12 qgis/build_qgis_project.py   # QGIS processing, 10 print layouts, map book, .qgz
DECK=presentation/Gujarat_Fabric_Waste_GIS_Project.pptx
node presentation/build_deck.js
cp "$DECK" presentation/fallback_no_embedded_fonts.pptx
python presentation/postprocess.py "$DECK" presentation/animations.json presentation/fonts
python presentation/postprocess.py presentation/fallback_no_embedded_fonts.pptx presentation/animations.json presentation/fonts --no-fonts
