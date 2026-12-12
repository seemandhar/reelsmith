#!/usr/bin/env bash
# One-time setup. Needs: python3.11+, ffmpeg, tmux, Google Chrome or Chromium, and Claude Code (`claude`).
set -euo pipefail
cd "$(dirname "$0")"
for c in ffmpeg ffprobe tmux claude; do command -v "$c" >/dev/null || echo "missing: $c"; done
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt
[ -f config.toml ] || cp config.example.toml config.toml
# fonts used by the beats (Google Fonts, OFL)
FD="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/reelsmith"; mkdir -p "$FD"
for f in "anton/Anton-Regular.ttf" "archivoblack/ArchivoBlack-Regular.ttf" "dmsans/DMSans%5Bopsz,wght%5D.ttf"; do
  curl -fsSL "https://github.com/google/fonts/raw/main/ofl/$f" -o "$FD/$(basename "${f//%5B*/}" .ttf).ttf" || true
done
fc-cache -f >/dev/null 2>&1 || true
if [ "${WITH_CHATTERBOX:-1}" = 1 ]; then
  (command -v python3.11 >/dev/null && python3.11 -m venv tts-env && tts-env/bin/pip install -q -r requirements-tts.txt) \
    || echo "Chatterbox env skipped; tts.py --engine kokoro still works"
fi
echo "Done. Edit config.toml, then try:  .venv/bin/python reelsmith.py make 1"
