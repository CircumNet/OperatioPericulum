#!/usr/bin/env zsh
set -e
ROOT=${0:A:h:h}
cd "$ROOT"
source .venv/bin/activate
python -m backend.app.init_db
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
