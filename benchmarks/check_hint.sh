#!/bin/bash
# Test-only readers exit 23 instead of invoking madvise when the hint is reached.
set -euo pipefail
cd /bench/join-tests/scale
for name in join join-by; do
  opts=()
  if [[ $name == join-by ]]; then opts=(--by attr); fi
  for trial in 'lt 10 0' 'lt 16383 0' 'lt 16384 23' 'nn 0 23' 'nu 0 0' 'eq 60000 0' 'ge 100&lt200 0' 'eq 5|ge10000 23' 'in 4,5,6 0'; do
    read -r op cutoff expected <<<"$trial"
    rc=0
    /bench/mark-$name "${opts[@]}" d131072.parquet dk nn 0 fk "$op" "$cutoff" amount '#' random131072-0.parquet >/tmp/out || rc=$?
    echo "$name $op $cutoff expected=$expected got=$rc"
    [[ $rc == "$expected" ]]
  done
done
