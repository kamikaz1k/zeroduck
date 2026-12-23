#!/bin/bash
set -euo pipefail
export ENGINE=${ENGINE:-/bench/table}
STDIN_CASES=table-stdin bash /scripts/query_check.sh
cd /bench/query-tests
passed=0 failed=0
while IFS=$'\t' read -r id column op value measure mode paths prefix; do
  read -ra files <<<"$paths"
  read -ra extra <<<"$prefix"
  args=("${extra[@]}" "$column" "$op" "$value" "$measure")
  if [[ $mode != simple ]]; then args+=("$mode"); fi
  status=0
  actual=$(timeout 8 "$ENGINE" "${args[@]}" "${files[@]}") || status=$?
  if [[ -e expected/$id ]]; then
    if [[ $status == 0 && "$actual" == "$(cat "expected/$id")" ]]; then ((passed+=1)); continue; fi
    # A byte frequency tie has no secondary order. Check rank and exact membership.
    if [[ $status == 0 && $measure == '*' && $mode == *'#'* && -n $actual ]] &&
       printf '%s\n' "$actual" | sort -s -C -t, -k2,2nr &&
       cmp -s <(printf '%s\n' "$actual" | sort -S 32M) <(sort -S 32M "expected/$id"); then
      ((passed+=1))
      continue
    fi
  elif [[ $status == 2 && -z $actual ]]; then ((passed+=1)); continue
  fi
  echo "$id $column $op $value $measure $mode exit=$status got=${actual:0:160}"
  ((failed+=1))
done <table-cases
echo "$passed table checks passed, $failed failed"
[[ $failed == 0 ]]
for spec in '= 1,120' '< 1,99' '<= 2,219' '> 2,-20' '>= 3,100' '<> 3,79'; do
  result=$(timeout 4 "$ENGINE" --sql "SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id ${spec% *} 1000" '' '' demo.parquet)
  [[ $result == "${spec#* }" ]]
done
for sql in 'SELECT wrong' 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= ' 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id == 1'; do
  status=0
  result=$(timeout 4 "$ENGINE" --sql "$sql" '' '' demo.parquet) || status=$?
  [[ $status == 2 && -z $result ]]
done
echo '9 SQL checks passed'
