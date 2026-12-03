#!/usr/bin/env bash
# One-time setup, free tools only. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { apt-get update && apt-get install -y ffmpeg; }
# MediaPipe needs EGL/GLES libraries on headless Linux
ldconfig -p | grep -q 'libEGL.so.1' || apt-get install -y libegl1 libgles2 libgl1
pip install -r requirements.txt
mkdir -p models
[ -f models/pose_landmarker_full.task ] || curl -fL -o models/pose_landmarker_full.task \
  https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task
echo "ready: put clips in raw/ and run python3 scripts/analyze.py"
