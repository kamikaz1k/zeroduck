#!/bin/bash
# Offline reproduction. See results/buckets/README.md for fixtures and limits.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/buckets.XXXXXX)
echo "Results in $out"
tests/layout.sh
for spec in engine/table-v27:length experiments/bucket:bucket experiments/narrow:narrow benchmarks/bucket-audit:bucket-audit; do
  .tools/zero pack --file "${spec%:*}.hex" --out ".build/${spec#*:}" --executable >/dev/null
done
.venv/bin/python tests/check_buckets.py
sandbox=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
  -w /bench --pids-limit=128 --mount type=volume,destination=/tmp --memory=5g --memory-swap=5g rust:1.90-slim-bookworm)
run() {
  local name=$1
  shift
  "${sandbox[@]}" "$@" >"$out/$name.csv" 2>"$out/$name.log"
  cat "$out/$name.csv"
}
case ${1:-all} in
  all|checks)
    bash benchmarks/table.sh >"$out/validation.log" 2>&1
    run audit bash /scripts/bucket_audit.sh
    run capacity bash /scripts/bucket_capacity.sh
    docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
      --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
      -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 --memory=1g --pids-limit=128 \
      rust:1.90-slim-bookworm bash /scripts/apache.sh >"$out/apache.tsv"
    .venv/bin/python tests/check_apache.py "$out/apache.tsv" ;;
  cost|small|full|pageviews) ;;
  *) echo 'Expected checks, cost, small, full, pageviews or all' >&2; exit 2 ;;
esac
if [[ ${1:-all} == cost || ${1:-all} == all ]]; then
  run cost bash /scripts/url_cost.sh
fi
if [[ ${1:-all} == small || ${1:-all} == all ]]; then
  run small env COMPARE_READER=length bash /scripts/join_trials.sh time columnsDistinctGroupsBuckets
  .venv/bin/python benchmarks/measure_summary.py "$out/small.csv"
fi
if [[ ${1:-all} == full || ${1:-all} == all ]]; then
  run full env READER=bucket bash /scripts/bucket_full.sh
  run higher env READER=bucket DUCK_MB=3500 bash /scripts/bucket_full.sh
  run final-full env DUCK_MB=3500 bash /scripts/bucket_full.sh
  .venv/bin/python benchmarks/bucket_summary.py "$out"
fi
if [[ ${1:-all} == pageviews || ${1:-all} == all ]]; then
  .venv/bin/python benchmarks/pageview_stats.py >"$out/metadata.csv"
  run pageviews bash /scripts/pageviews.sh
  run prune env COMPARE_READER=narrow bash /scripts/join_trials.sh time columnsPageViews
  .venv/bin/python benchmarks/measure_summary.py "$out/prune.csv"
fi
