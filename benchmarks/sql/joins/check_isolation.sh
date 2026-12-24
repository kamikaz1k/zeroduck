#!/bin/bash
# Run only after control.sh --promote finishes, with its binset intact.
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=${1:-$(mktemp -d .build/sql-isolation.XXXXXXXX)}
echo "$out"
mkdir -p "$out" .build/vm-input
[[ ! -e $out/forward.csv && ! -e $out/reverse.csv ]]
stage=$(mktemp -d .build/vm-input/sql-isolation.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
chmod 755 "$stage"
cp examples/orders.parquet "$stage/"
bash benchmarks/sql/joins/guard.sh "$stage" > "$out/pack.log"
.venv/bin/python -B benchmarks/sql/joins/promotion.py --guard "$stage/guard"
for direction in forward reverse; do
  echo "Starting isolation $direction"
  .venv/bin/python -B benchmarks/vm/host_memory.py "$out/$direction-host.csv" "isolation-$direction" \
    benchmarks/vm/guests.sh apple bash /scripts/sql/joins/isolation.sh "/inputs/${stage##*/}" "$direction" \
    > "$out/$direction.csv" 2> "$out/$direction.log"
  tail -1 "$out/$direction.log"
done
