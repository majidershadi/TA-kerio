#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PYTHON:-python3}"
"$py" -B -m unittest discover -s tests -v
"$py" -B scripts/package.py
