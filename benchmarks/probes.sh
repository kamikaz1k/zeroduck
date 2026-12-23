#!/bin/bash
# From the project root with the original ClickBench shards and Linux DuckDB in .build.
set -euo pipefail
cd "$(dirname "$0")/.."
tests/layout.sh
.venv/bin/python benchmarks/probes/controls.py
for item in engine/table-v23:v23 experiments/distinct-runs:run-set experiments/distinct-tag:tag-set \
    experiments/distinct-touch:touch-set benchmarks/probes/reader:probed benchmarks/probes/usage:usage; do
  .tools/zero pack --file "${item%:*}.hex" --out ".build/${item#*:}" --executable >/dev/null
done
out=$(mktemp -d .build/probes.XXXXXX)
echo "Results in $out"
container=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
  -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 --memory=3g --pids-limit=128)
run() { "${container[@]}" rust:1.90-slim-bookworm bash "$@"; }
compare() {
  local candidate=$1 suite=$2 user=${3:-} group=${4:-}
  local file=$out/$candidate-$suite
  "${container[@]}" -e COMPARE_READER=v23 -e CLICK_READER="$candidate" -e DISTINCT_QUERY="$user" -e GROUP_QUERY="$group" \
    rust:1.90-slim-bookworm bash /scripts/join_trials.sh time "$suite" >"$file.csv" 2>"$file.log"
  .venv/bin/python benchmarks/compare_sets.py "$file.csv"
}
compare table columnsReuse
compare table columnsDistinct
compare table columnsDistinctGroups
run /scripts/join_trials.sh memory columnsDistinct >"$out/memory-columnsDistinct.csv" 2>"$out/memory-columnsDistinct.log"
for suite in columnsDistinctPasses columnsDistinctGroupsPasses; do
  run /scripts/join_trials.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
  .venv/bin/python benchmarks/column_report.py "$out/$suite.csv"
  run /scripts/join_trials.sh memory "$suite" >"$out/memory-$suite.csv" 2>"$out/memory-$suite.log"
done
if [[ ${1:-} == full ]]; then
  compare table columnsDistinct100
  compare table columnsDistinctGroups100 '' Q9
  run /scripts/distinct_check.sh >"$out/full.log" 2>&1
  run /scripts/join_trials.sh verify columnsDistinctGroups100 >"$out/top.log" 2>&1
  run /scripts/probes/capacity.sh >"$out/capacity.log" 2>&1
  run /scripts/probes/large.sh >"$out/large.log" 2>&1
  run /scripts/probes/run.sh >"$out/base.csv" 2>"$out/base.log"
  .venv/bin/python benchmarks/probes/report.py "$out/base.csv"
  for suite in columnsDistinct columnsDistinctGroups; do compare touch-set "$suite"; done
  for suite in columnsDistinct columnsDistinct100; do compare run-set "$suite" Q5; done
  for suite in columnsDistinctGroups columnsDistinctGroups100; do
    compare run-set "$suite" '' Q9
    compare tag-set "$suite" '' Q9
  done
fi
