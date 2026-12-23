#!/bin/bash
# Uses the Linux ARM64 DuckDB CLI, TPC-H extension and Parquet files already in .build.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/measures.XXXXXX)
echo "Writing to $out"
tests/layout.sh
for spec in engine/table-v24:v24 experiments/measures-base:pre-mask experiments/byte-last:byte-last; do
  .tools/zero pack --file "${spec%:*}.hex" --out ".build/${spec#*:}" --executable >/dev/null
done
run() {
  local name=$1 suite=$2
  shift 2
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
    -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 --memory=3g --pids-limit=128 \
    rust:1.90-slim-bookworm env "$@" bash /scripts/join_trials.sh time "columns$suite" >"$out/$name.csv" 2>"$out/$name.log"
  .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv"
}
case ${1:-release} in
  release|full)
    run release Measures COMPARE_READER=v24
    run release100 Measures100
    [[ ${1:-release} == full ]] || exit 0 ;;
  profiles) ;;
  *) echo 'Expected release, profiles or full' >&2; exit 2 ;;
esac
.venv/bin/python benchmarks/measure_pages.py >"$out/pages.csv"
.venv/bin/python benchmarks/measure_decimal.py
.venv/bin/python benchmarks/byte_reuse.py
run mask Mask COMPARE_READER=pre-mask
run ranges Ranges COMPARE_READER=pre-mask
run reuse ByteReuse COMPARE_READER=table
run phrases Distinct CLICK_READER=byte-last COMPARE_READER=table DISTINCT_QUERY=Q6
run phrases100 Distinct100 CLICK_READER=byte-last COMPARE_READER=table DISTINCT_QUERY=Q6
