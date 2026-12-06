#!/usr/bin/env bash
# Usage: ./run.sh register_a.csv register_b.csv matches.csv
# Matches company records between two registers. Python 3 standard library only; no network.
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "usage: $0 register_a.csv register_b.csv matches.csv" >&2
    exit 2
fi

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
    echo "error: python3 not found (see SETUP.md)" >&2
    exit 1
fi

# Resolve inputs to absolute paths so the script works from any directory.
abs() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "$PWD" "$1" ;; esac; }
A="$(abs "$1")"; B="$(abs "$2")"; OUT="$(abs "$3")"

# -I: isolated mode (ignores user site-packages / env vars) so results are reproducible.
exec "$PY" -I "$HERE/src/match.py" "$A" "$B" "$OUT"
