#!/bin/bash
# joins the pieces into comune.js (the file the scene engine loads) and rebuilds index.html
cd "$(dirname "$0")/.." && cat pezzi/*.js > comune.js && python3 ../../../jarvis-studio/scena/scena.py . monta
