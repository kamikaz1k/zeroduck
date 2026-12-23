#!/bin/bash
# Compare atomic retries, release timing and distinct capacity controls.
set -euo pipefail
cd "$(dirname "$0")/.."
tests/layout.sh
.venv/bin/python benchmarks/skew.py
.venv/bin/python benchmarks/string_stress.py
for item in engine/table-v19:v19 engine/table-v21:v21 engine/table-v22:v22 \
    experiments/distinct-flat:flat-set experiments/distinct-banks:banks \
    experiments/distinct-four:four benchmarks/counters/direct:direct-counter \
    benchmarks/counters/batched:batched-counter; do
  .tools/zero pack --file "${item%:*}.hex" --out ".build/${item#*:}" --executable
done
out=$(mktemp -d .build/counter-run.XXXXXX)
echo "Results in $out"
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
run /scripts/counters/run.sh >"$out/retries.csv"
for suite in columnsDistinct columnsDistinctGroups columnsSkew columnsPhrases columnsMembership columnsStress; do
  run /scripts/distinct_trials.sh "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
  .venv/bin/python benchmarks/compare_sets.py "$out/$suite.csv"
done
probes=(columnsDistinct columnsDistinctGroups)
if [[ ${1:-} == full ]]; then
  probes+=(columnsDistinct100)
  run /scripts/distinct_trials.sh columnsDistinct100 >"$out/large.csv" 2>"$out/large.log"
  .venv/bin/python benchmarks/compare_sets.py "$out/large.csv"
fi
for suite in "${probes[@]}"; do
  run /scripts/distinct_trials.sh "$suite" four >"$out/four-$suite.csv" 2>"$out/four-$suite.log"
  .venv/bin/python benchmarks/compare_sets.py "$out/four-$suite.csv"
done
