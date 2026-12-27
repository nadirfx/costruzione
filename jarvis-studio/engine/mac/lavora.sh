#!/bin/sh
# Avviato dall'app Jarvis: monta il lavoro <id> con tutto quello che sta in ~/JarvisMotore.
M=${JARVIS_BASE:-$HOME/JarvisMotore}
export PATH="$M/node_modules/@ffmpeg-installer/darwin-arm64:$M/node_modules/@ffprobe-installer/darwin-arm64:$PATH:/usr/local/bin:/opt/homebrew/bin"
export PLAYWRIGHT_BROWSERS_PATH="$M/browser" HF_HUB_OFFLINE=1
exec "$M/venv/bin/python" "$M/repo/jarvis-studio/engine/mac/lavora.py" "$1"
