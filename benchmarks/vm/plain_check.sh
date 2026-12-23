#!/bin/bash
# Required PLAIN pages. Check the exact storage span, the last partial queue,
# and strict rejection of page leftovers by the selected inner loop.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/plain-audit/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/plain-audit.sha256)
for exe in "$@" plain-hit; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/plain-*
good=("$tmp"/good-*.parquet)
bad=("$tmp"/bad-*.parquet)
[[ ${#good[@]} == 28 && ${#bad[@]} == 166 ]]
for op in ne starts_with; do
  where='k IS NOT NULL'
  if [[ $op == ne ]];then where+=" AND k<>''::BLOB";fi
  for kind in scalar counts;do
    if [[ $kind == scalar ]];then
      args=(k "$op" : %);mode=@
      sql="SELECT count(DISTINCT k) FROM read_parquet('$tmp/good-*.parquet') WHERE $where"
    else
      args=(--by k k "$op" : '*');mode='#'
      sql="SELECT '0x'||hex(k),count(*) FROM read_parquet('$tmp/good-*.parquet') WHERE $where GROUP BY k"
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/oracle"
    for exe in "$@";do
      for sched in '' + '^';do
        timeout 30 "$tmp/$exe" "${args[@]}" "$sched$mode" "${good[@]}" >"$tmp/out"
        if [[ $kind == counts ]];then sort -s -C -t, -k2,2nr "$tmp/out";fi
        sort "$tmp/out" | cmp - "$tmp/oracle"
      done
      echo "$exe $op $kind all 28 pages matched DuckDB on all three schedules"
    done
    if [[ $kind == scalar || $op == ne ]];then
      for f in "${good[@]}"; do
        status=0
        timeout 5 "$tmp/plain-hit" "${args[@]}" "$mode" "$f" >"$tmp/out" || status=$?
        [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "route $f $op $kind $status";exit 1; }
      done
      echo "checked $op $kind route on every valid page"
    fi
  done
done
for exe in "$@";do
  count=0
  for f in "${bad[@]}"; do
    for sched in '' + '^';do
      status=0
      timeout 15 "$tmp/$exe" k starts_with : % "$sched@" "$tmp/good-17-0.parquet" "$f" >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "bad page $f $exe $sched got $status";exit 1; }
      ((++count))
    done
  done
  echo "$exe $count late length and exhaustion errors rejected before output"
done
