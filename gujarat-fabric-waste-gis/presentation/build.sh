#!/usr/bin/env bash
# Rebuild everything: analysis -> slide maps -> deck -> animations + embedded fonts
# Needs: python (geopandas, matplotlib, requests, fonttools), node (pptxgenjs, react, react-dom, react-icons, sharp)
# APPLY_THEME must point to apply_theme.js from the pptx skill (writes theme colours into the deck).
set -euo pipefail
cd "$(dirname "$0")/.."
python analysis/run_analysis.py
SLIDE_MAPS=1 python analysis/run_analysis.py
python - <<'PY'
import json, glob
from PIL import Image
r = {p.split('/')[-1][:-4]: round(Image.open(p).width / Image.open(p).height, 4) for p in sorted(glob.glob('outputs/maps/slide/m*.png'))}
json.dump(r, open('outputs/maps/slide/ratios.json', 'w'), indent=1)
PY
DECK=presentation/Gujarat_Fabric_Waste_GIS_Project.pptx
node presentation/build_deck.js
cp "$DECK" presentation/fallback_no_embedded_fonts.pptx
python presentation/postprocess.py "$DECK" presentation/animations.json presentation/fonts
python presentation/postprocess.py presentation/fallback_no_embedded_fonts.pptx presentation/animations.json presentation/fonts --no-fonts
