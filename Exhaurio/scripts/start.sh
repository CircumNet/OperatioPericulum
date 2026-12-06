#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
source .venv/bin/activate
python -m backend.app.init_db
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!
(cd frontend && npm run dev -- --host 0.0.0.0) &
WEB_PID=$!
cleanup(){ kill "$API_PID" "$WEB_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
wait
