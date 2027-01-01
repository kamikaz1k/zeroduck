#!/bin/bash
# Pass an example flag for disposable data on the same guest.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
base=$root/.build/vm-input
native=$base/analytics
if [[ $# -gt 0 && ( ( $1 != --example && $1 != --example-dates && $1 != --example-join ) || $# -gt 2 ) ]]; then
  echo "Usage: bash benchmarks/analytics/qualify.sh [--example|--example-dates|--example-join [SQL]]" >&2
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

if [[ ${1:-} == --example-join ]]; then
  .venv/bin/python -B benchmarks/analytics/qa_join_fixtures.py "$stage"
  for pair in lineitem,l_shipmode orders,o_orderpriority; do
    table=${pair%,*}
    ./zeroduck --publish-analytics --objects "$stage/objects" --pin "$stage/$table.json" \
      --table "$table" --index "${pair#*,}" "$stage/$table"-*.parquet >&2
  done
  statement=$(PYTHONPATH="$root/benchmarks/analytics" .venv/bin/python -B -c 'from qa_cases import Q12; print(Q12)')
  "${driver[@]}" "$scripts/qa_cli.py" --native-dir "$images" --objects "$guest/objects" \
    --pin "$guest/lineitem.json" --lookup-pin "$guest/orders.json" --stats -q "${2:-$statement}"
elif [[ $# -gt 0 ]]; then
  if [[ $1 == --example-dates ]]; then
    .venv/bin/python -B benchmarks/analytics/qa_value_fixtures.py "$stage"
    table=lineitem
    indexed=l_shipdate
    statement="SELECT SUM(l_extendedprice * l_discount) AS revenue FROM lineitem WHERE l_shipdate >= DATE '1994-01-01' AND l_shipdate < DATE '1994-01-01' + INTERVAL 1 YEAR AND l_discount BETWEEN .05 AND .07 AND l_quantity < 24"
  else
    .venv/bin/python -B benchmarks/analytics/qa_fixtures.py "$stage" >&2
    table=sales
    indexed=region
    statement="SELECT region, product_category, SUM(revenue), AVG(quantity) FROM sales WHERE region IN ('US','UK') AND revenue > 100 GROUP BY 1,2 HAVING SUM(revenue)>100 ORDER BY 3 DESC,1,2 LIMIT 10"
  fi
  ./zeroduck --publish-analytics --objects "$stage/objects" --pin "$stage/table.json" \
    --table "$table" --index "$indexed" "$stage"/part-*.parquet >&2
  "${driver[@]}" "$scripts/qa_cli.py" --native-dir "$images" --objects "$guest/objects" \
    --pin "$guest/table.json" --stats -q "${2:-$statement}"
else
  .venv/bin/python -B benchmarks/analytics/qa_test_pins.py "$stage" "$native"
  .venv/bin/python -B benchmarks/analytics/qa_codec_fixtures.py "$stage" "$native"
  .venv/bin/python -B benchmarks/analytics/qa_key_fixtures.py "$stage"
  "${driver[@]}" "$scripts/qa_qualify.py" "$images" "$guest"
fi
