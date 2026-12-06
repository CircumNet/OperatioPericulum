#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
make build
source .venv/bin/activate 2>/dev/null || true
echo "== Smoke test =="
./bin/secplat version
./bin/secplat scan 127.0.0.1 --ports 20-25 || true
echo '{"hello":"world"}' | ./rust/parser/parser
./bin/secplat plugin hello world
