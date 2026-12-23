#!/bin/bash
# Use the matching local TPC-H extension. The date comparison also needs January 2024 NYC yellow taxi.
set -euo pipefail
cd "$(dirname "$0")/.."
tests/layout.sh
.venv/bin/python benchmarks/decimal_probe.py
out=$(mktemp -d .build/decimal-run.XXXXXX)
echo "Results in $out"
suites=(columnsDecimal)
if [[ ${1:-} == dates ]]; then
  test -s .build/real/yellow/01.parquet
  suites+=(columnsDates)
fi
for suite in "${suites[@]}"; do
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm \
    bash /scripts/join_trials.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
  .venv/bin/python benchmarks/column_report.py "$out/$suite.csv"
done
