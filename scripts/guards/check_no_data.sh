#!/usr/bin/env bash
# Fail if anything that looks like the hackathon's raw GRID data is tracked.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
bad=0
if git ls-files | grep -Ei '\.(zst|jsonl|parquet|pkl|csv|sqlite|duckdb)$'; then echo "raw-data file types tracked"; bad=1; fi
if git ls-files | grep -Ei '(^|/)(stl-hackathon-2026-grid-starter|meta|raw|extracts?|cache)/'; then echo "data-like directory tracked"; bad=1; fi
# GRID feed markers that only appear in raw event or state records, written as JSON keys
# ("seriesState": ...). Code that reads those keys (e.get("seriesState")) doesn't match.
# Synthetic test builders in core/ and app/ code files are excluded; data files never are.
EXCL=(':!scripts/guards/*' ':!core/**/*.py' ':!app/**/*.ts' ':!app/**/*.tsx')
if git grep -nIE '"(seriesState|gameState|seriesStateDelta|occurredAt|sequenceNumber)"[[:space:]]*:' -- . "${EXCL[@]}"; then echo "raw GRID record markers found"; bad=1; fi
if git grep -nIE '"(position|positions)"[[:space:]]*:[[:space:]]*\{[^}]*"x"' -- . "${EXCL[@]}"; then echo "position records found"; bad=1; fi
[ "$bad" = 0 ] && echo "no-data ok"
exit $bad
