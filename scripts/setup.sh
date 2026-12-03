#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/build.sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
python3 scripts/generate_benchmark.py
ctest --test-dir build --output-on-failure
