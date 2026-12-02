#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
python3 scripts/guards/check_paths.py
python3 scripts/guards/check_json.py
python3 scripts/guards/check_terms.py
bash scripts/guards/check_no_data.sh
