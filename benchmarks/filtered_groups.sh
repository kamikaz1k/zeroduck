#!/bin/bash
# Local 100-shard ClickBench data and Docker image already present.
set -euo pipefail
cd "$(dirname "$0")/.."
job=${1:-all}
case "$job" in
  checks|profile|stages|timings|all) ;;
  *) echo 'Usage: benchmarks/filtered_groups.sh [checks|profile|stages|timings|all]' >&2; exit 2 ;;
esac
out=$(mktemp -d .build/filtered-groups.XXXXXX)
echo "Results in $out"
tests/layout.sh
.venv/bin/python benchmarks/filtered_data.py
.tools/zero pack --file benchmarks/sampler-v29.hex --out .build/profile29 --executable >/dev/null
.tools/zero pack --file benchmarks/sampler-v30.hex --out .build/profile30 --executable >/dev/null
for name in cache compact mix both stride; do
  .tools/zero pack --file experiments/filtered-$name.hex --out .build/filtered-$name --executable >/dev/null
done
box=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
  -w /bench --pids-limit=128 --mount type=volume,destination=/tmp --memory=5g --memory-swap=5g rust:1.90-slim-bookworm)
trial() {
  local name=$1 suite=$2
  shift 2
  "${box[@]}" env "$@" bash /scripts/join_trials.sh time "$suite" >"$out/$name.csv" 2>"$out/$name.log"
  .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv"
}
reports=columnsDistinctGroupsReports
if [[ $job == checks || $job == all ]]; then
  bash benchmarks/table.sh >"$out/validation.log" 2>&1
  tail -5 "$out/validation.log"
  "${box[@]}" bash /scripts/filtered_check.sh >"$out/groups.csv" 2>"$out/groups.log"
  cat "$out/groups.csv"
  .tools/zero pack --file benchmarks/bucket-audit.hex --out .build/bucket-audit --executable >/dev/null
  "${box[@]}" bash /scripts/bucket_capacity.sh >"$out/capacity.csv" 2>"$out/capacity.log"
fi
if [[ $job == profile || $job == all ]]; then
  "${box[@]}" bash /scripts/filtered_profile.sh >"$out/profile.csv" 2>"$out/profile.log"
  .venv/bin/python benchmarks/filtered_report.py "$out/profile.csv" | tee "$out/profile.md"
  "${box[@]}" bash /scripts/filtered_profile.sh after >"$out/after.csv" 2>"$out/after.log"
  .venv/bin/python benchmarks/filtered_report.py "$out/after.csv" after | tee "$out/after.md"
fi
if [[ $job == stages || $job == all ]]; then
  trial cache columnsFiltered COMPARE_READER=v29 GROUP_READER=filtered-cache
  trial cache-reports "$reports" COMPARE_READER=v29 PRED_READER=filtered-cache
  trial mix columnsFiltered COMPARE_READER=filtered-cache GROUP_READER=filtered-mix SHAPES='many hot spread'
  for name in compact both stride; do
    trial "$name" columnsFiltered COMPARE_READER=filtered-cache GROUP_READER=filtered-$name SHAPES='many spread'
    trial "$name-reports" "$reports" COMPARE_READER=filtered-cache PRED_READER=filtered-$name
    if [[ $name != compact ]]; then
      trial "$name-hits" columnsFilteredHits COMPARE_READER=filtered-cache GROUP_READER=filtered-$name
    fi
  done
fi
if [[ $job == timings || $job == all ]]; then
  trial unmasked columnsDistinctGroupsBounded COMPARE_READER=v29
  trial matched columnsFiltered COMPARE_READER=v29 SCHEDULES='files groups'
  trial alternate "$reports" COMPARE_READER=v29 REPORT_SCHEDULE=groups
  for name in release repeat third; do trial "$name" "$reports" COMPARE_READER=v29; done
  .venv/bin/python benchmarks/filtered_summary.py "$out"
fi
