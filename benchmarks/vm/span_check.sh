#!/bin/bash
# Deliberately unique winners. Check their exact bytes and order.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
files=(/tmp/holdout/rank-spans/spans-*.parquet)
[[ ${#files[@]} == 8 && $# -gt 0 ]]
printf -v paths "'%s'," "${files[@]}"
for exe in "$@"; do cp /binset/"$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
from="FROM read_parquet([${paths%,}])"
for shape in count masked distinct composite; do
  prefix=(--by s s ne : '*')
  projection="'0x'||hex(s)"
  group=s
  aggregate='count(*)'
  predicate="s<>''::BLOB"
  mode='#'
  case $shape in
    masked) prefix=(--by s p gt 0 '*'); projection="coalesce('0x'||hex(s),'NULL')"; predicate='p>0' ;;
    distinct) prefix=(--by s s ne : u); aggregate='count(DISTINCT u)'; mode='#d' ;;
    composite) prefix=(--by s s ne : n); projection="coalesce(n::VARCHAR,'NULL'),$projection"; group=s,n; mode='#c' ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT $projection,$aggregate c $from WHERE $predicate GROUP BY $group ORDER BY c DESC LIMIT 65" >"$tmp/reference"
  awk -F, 'NR>1 && prev<=$NF {bad=1} {prev=$NF} END {exit (bad || NR!=65)}' "$tmp/reference"
  for k in ${LIMITS:-1 10 63 64 65}; do
    [[ $k != 65 || $shape != composite ]] || continue
    head -n "$k" "$tmp/reference" >"$tmp/check"
    for sched in + '^'; do
      for exe in "$@"; do
        timeout 60 "$tmp/$exe" "${prefix[@]}" "$sched$mode$k" "${files[@]}" >"$tmp/out" ||
          { echo "failed $shape $exe $sched$mode$k"; exit 1; }
        cmp "$tmp/check" "$tmp/out" || { echo "mismatch $shape $exe $sched$mode$k"; exit 1; }
      done
    done
    echo "$shape $k both schedules $(sha256sum <"$tmp/check")"
  done
done
