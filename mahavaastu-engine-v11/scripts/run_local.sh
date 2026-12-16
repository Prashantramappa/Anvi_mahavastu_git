#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Starting MahaVastu Planner at http://127.0.0.1:8000 (API docs at /docs)"
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
