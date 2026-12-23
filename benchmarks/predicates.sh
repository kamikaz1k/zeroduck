#!/bin/bash
# Offline. Existing 100 ClickBench shards, Linux ARM64 DuckDB and Docker image.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/predicates.XXXXXX)
echo "Results in $out"
tests/layout.sh
for spec in chain:chain unfused:unfused-pred fused:pred-fused stats:pred-stats; do
  .tools/zero pack --file "experiments/predicate-${spec%:*}.hex" --out ".build/${spec#*:}" --executable >/dev/null
done
sandbox=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
  -w /bench --pids-limit=128 --mount type=volume,destination=/tmp --memory=5g --memory-swap=5g rust:1.90-slim-bookworm)
run() {
  local name=$1 suite=$2 job=$3
  shift 3
  "${sandbox[@]}" env "$@" bash /scripts/join_trials.sh "$job" "$suite" >"$out/$name.csv" 2>"$out/$name.log"
  if [[ $job == time ]]; then
    .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv"
  else
    cat "$out/$name.csv"
  fi
}
reports=columnsDistinctGroupsReports
case ${1:-all} in
  all|checks|timings|stages) ;;
  *) echo 'Usage: benchmarks/predicates.sh [checks|timings|stages|all]' >&2; exit 2 ;;
esac
if [[ ${1:-all} == checks || ${1:-all} == all ]]; then
  bash benchmarks/table.sh >"$out/validation.log" 2>&1
  tail -4 "$out/validation.log"
fi
if [[ ${1:-all} != stages ]]; then
  run groups "$reports" all
  run top "$reports" verify
  mv "$out/top.csv" "$out/top.txt"
fi
if [[ ${1:-all} == stages || ${1:-all} == all ]]; then
  run chain columnsChain time PRED_READER=chain
  run unfused "$reports" time PRED_READER=unfused-pred
  run fused "$reports" time PRED_READER=pred-fused COMPARE_READER=unfused-pred
fi
if [[ ${1:-all} == timings || ${1:-all} == all ]]; then
  run mask "$reports" time COMPARE_READER=pred-stats
  run control columnsPageViews time COMPARE_READER=v28
  run counts columnsChain time
  for name in release repeat third; do run "$name" "$reports" time; done
  .venv/bin/python benchmarks/predicate_summary.py "$out"
fi
