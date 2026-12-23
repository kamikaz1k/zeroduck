#!/bin/bash
# Requires ClickBench hits/0..7 and the Linux ARM64 DuckDB CLI in .build.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/columns.XXXXXX)
echo "Results in $out"
bash benchmarks/table.sh | tee "$out/validation.log"
for suite in columnsGroup columnsMulti columnsFour; do
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm \
    bash /scripts/join_trials.sh time "$suite" >"$out/final-$suite.csv" 2>"$out/final-$suite.log"
done
.venv/bin/python benchmarks/column_report.py "$out"/final-*.csv | tee "$out/tables.md"
