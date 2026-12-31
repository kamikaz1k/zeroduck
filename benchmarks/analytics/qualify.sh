#!/bin/bash
# Pass --example for a small, disposable query on the same guest.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
base=$root/.build/vm-input
native=$base/analytics
if [[ $# -gt 0 && ( $1 != --example || $# -gt 2 ) ]]; then
  echo "Usage: bash benchmarks/analytics/qualify.sh [--example [SQL]]" >&2
  exit 2
fi
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$root/benchmarks/remote_stream:$root/benchmarks/movielens"
stage=$(mktemp -d "$base/analytics-check.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT

if [[ $(uname -sm) == 'Linux aarch64' ]]; then
  driver=(python3 -B -S)
  guest=$stage
  scripts=$root/benchmarks/analytics
  images=$native
else
  rt=scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
  [[ -x $base/$rt ]] || { echo "Prepare the Linux guest. See benchmarks/scatter/README.md." >&2; exit 1; }
  driver=(container exec zerolang-parquet env PYTHONPATH=/scripts/remote_stream:/scripts/movielens
          "/inputs/$rt" -B -S)
  guest="/inputs/$(basename "$stage")"
  scripts=/scripts/analytics
  images=/inputs/analytics
fi

if [[ ${1:-} == --example ]]; then
  .venv/bin/python -B benchmarks/analytics/qa_fixtures.py "$stage" >&2
  ./zeroduck --publish-analytics --objects "$stage/objects" --pin "$stage/table.json" \
    --table sales --index region "$stage"/part-*.parquet >&2
  statement="SELECT region, product_category, SUM(revenue), AVG(quantity) FROM sales WHERE region IN ('US','UK') AND revenue > 100 GROUP BY 1,2 HAVING SUM(revenue)>100 ORDER BY 3 DESC,1,2 LIMIT 10"
  "${driver[@]}" "$scripts/qa_cli.py" --native-dir "$images" --objects "$guest/objects" \
    --pin "$guest/table.json" --stats -q "${2:-$statement}"
else
  .venv/bin/python -B benchmarks/analytics/qa_test_pins.py "$stage" "$native"
  "${driver[@]}" "$scripts/qa_qualify.py" "$images" "$guest"
fi
