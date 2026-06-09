#!/usr/bin/env bash
#
# Idempotent setup for the video-breakdown skill.
# Safe to run repeatedly — it only fixes what's missing.
#
# Run from your project's working directory:
#   bash .claude/skills/video-breakdown/scripts/setup.sh
#
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
READY=1

echo "=== video-breakdown setup ==="

# 1. ffmpeg (needed by yt-dlp to merge video+audio). Requires sudo to install.
if command -v ffmpeg >/dev/null 2>&1; then
  echo "[ok]   ffmpeg found: $(ffmpeg -version | head -n1)"
else
  echo "[NEED] ffmpeg is missing. Install it yourself (needs sudo):"
  echo "         Debian/Ubuntu : sudo apt install -y ffmpeg"
  echo "         macOS         : brew install ffmpeg"
  READY=0
fi

# 2. Python virtual environment.
if [ -d .venv ]; then
  echo "[ok]   .venv already exists"
else
  echo "[..]   creating .venv"
  if ! python3 -m venv .venv 2>/dev/null; then
    echo "[NEED] python3 venv module missing. On Debian/Ubuntu install it (needs sudo):"
    echo "         sudo apt install -y python3-venv"
    READY=0
  fi
fi

# 3. Python dependencies.
if [ -d .venv ]; then
  echo "[..]   installing dependencies"
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r "$SKILL_DIR/requirements.txt"
  echo "[ok]   dependencies installed"
fi

# 4. .env with the API key.
if [ -f .env ] && grep -q "GEMINI_API_KEY" .env; then
  echo "[ok]   GEMINI_API_KEY present in .env"
else
  echo "[..]   scaffolding .env (you must add your real key)"
  if [ ! -f .env ]; then
    printf 'GEMINI_API_KEY=\n' > .env
  elif ! grep -q "GEMINI_API_KEY" .env; then
    printf 'GEMINI_API_KEY=\n' >> .env
  fi
  echo "[NEED] Edit .env and set GEMINI_API_KEY=<your key>"
  echo "         Get one at: https://aistudio.google.com/apikey"
  READY=0
fi

# 5. Keep secrets out of git.
if [ ! -f .gitignore ] || ! grep -q "^\.env$" .gitignore 2>/dev/null; then
  printf '.venv/\n.env\n*.mp4\n__pycache__/\n' >> .gitignore
  echo "[ok]   added .env/.venv/*.mp4 to .gitignore"
fi

echo "================================"
if [ "$READY" -eq 1 ]; then
  echo "READY: environment is set up. Run an analysis with:"
  echo "  .venv/bin/python $SKILL_DIR/scripts/analyze.py \"<VIDEO_URL>\""
else
  echo "ACTION NEEDED: resolve the [NEED] items above, then re-run this script."
  exit 1
fi
