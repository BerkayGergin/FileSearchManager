#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
port="${1:-8501}"
if [[ ! "$port" =~ ^[0-9]{1,5}$ ]] || (( 10#$port < 1 || 10#$port > 65535 )); then
    echo "Invalid port: $port" >&2; exit 2
fi
if [[ ! -x build/filesearch ]]; then bash scripts/build.sh; fi
if [[ -x .venv/bin/python ]]; then PY=.venv/bin/python; else PY=python3; fi
exec "$PY" -m streamlit run gui/app.py --server.address 127.0.0.1 --server.port "$port" --server.headless true
