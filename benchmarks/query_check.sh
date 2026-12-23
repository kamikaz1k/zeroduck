#!/bin/bash
set -eu
passed=0
failed=0
while IFS='|' read -r name column op cutoff agg expected; do
  status=0
  actual=$(timeout 4 "${ENGINE:-/bench/query}" "$column" "$op" "$cutoff" "$agg" <"/bench/query-tests/$name.parquet") || status=$?
  if [[ $expected == reject && $status == 2 && -z $actual ]] || [[ $expected != reject && $status == 0 && $actual == "$expected" ]]; then
    ((passed+=1))
  else
    echo "$name $column $op $cutoff $agg expected=$expected got=$actual exit=$status"
    ((failed+=1))
  fi
done < "/bench/query-tests/${STDIN_CASES:-cases}"
echo "$passed passed, $failed failed"
[[ $failed == 0 ]]
