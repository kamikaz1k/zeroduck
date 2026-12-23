#!/bin/bash
# Eight original ClickBench shards and Linux ARM64 DuckDB in .build.
# Pass full to also scan all 100 original shards.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/click-reads.XXXXXX)
echo "Results in $out"
bash benchmarks/table.sh | tee "$out/validation.log"
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
suites=(columnsPhrases columnsClick8 columnsDistinct columnsDistinctGroups)
if [[ ${1:-} == full ]]; then
  for i in {0..99}; do test -s ".build/real/hits/$i.parquet"; done
  suites+=(columnsClick100 columnsDistinct100 columnsDistinctGroups100)
fi
for suite in "${suites[@]}"; do
  run /scripts/join_trials.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
  .venv/bin/python benchmarks/column_report.py "$out/$suite.csv"
done
run /scripts/click_limit.sh 2>&1 | tee "$out/full-output.log"
if [[ ${1:-} == full ]]; then run /scripts/distinct_check.sh 2>&1 | tee "$out/distinct-check.log"; fi
for job in memory duck-memory; do
  for suite in columnsPhrases columnsDistinct columnsDistinctGroups; do
    run /scripts/join_trials.sh "$job" "$suite" >"$out/$job-$suite.csv" 2>"$out/$job-$suite.log"
  done
done
