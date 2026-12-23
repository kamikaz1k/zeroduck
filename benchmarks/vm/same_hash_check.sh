#!/bin/bash
# Check both real 64-bit collisions and exact composite ties.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/same-hash/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/same-hash.sha256)
read -r count examples sets <"$tmp/expected"
[[ $examples == 56 && $sets -gt 100 && $count -gt 100 ]]
readers=(v47 vector-{wide,full,long} twin-{wide,full,long})
for exe in "${readers[@]}" vector-trace twin-trace; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
files=("$tmp"/case-*.parquet)
[[ ${#files[@]} == 8 ]]
from="FROM read_parquet('$tmp/case-*.parquet') WHERE s<>''::BLOB"
duck_answer() {
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT $1 $from $2"
}
duck_answer 'count(DISTINCT s)' '' >"$tmp/number"
printf '%s\n' "$count" | cmp "$tmp/number" -
duck_answer "'0x'||hex(s),count(*)" 'GROUP BY s ORDER BY 2 DESC' >"$tmp/all"
duck_answer "'0x'||hex(s),count(DISTINCT n)" 'GROUP BY s ORDER BY 2 DESC' >"$tmp/distinct"
duck_answer "coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)" 'GROUP BY n,s ORDER BY 3 DESC' >"$tmp/pairs"
for key in all distinct; do
  [[ $(wc -l <"$tmp/$key") == "$count" ]]
  sort "$tmp/$key" >"$tmp/$key.sorted"
done
for family in vector twin;do
  timeout 25 "$tmp/$family-trace" s ne : % @ "${files[0]}" >"$tmp/out" 2>"$tmp/hash"
  cmp "$tmp/number" "$tmp/out"
  cmp "$tmp/$family.pairs" "$tmp/hash"
done
checked=0
compare_case() {
  local expected=$1
  shift
  timeout 30 "$tmp/$exe" "$@" "${files[@]}" >"$tmp/out"
  case "$expected" in
    number) cmp "$tmp/number" "$tmp/out" ;;
    all|distinct) sort "$tmp/out" | cmp "$tmp/$expected.sorted" - ;;
    *) awk -v k=10 -f /scripts/vm/verify_ties.awk "$tmp/${expected%10}" "$tmp/out" ;;
  esac
  ((++checked))
}
for exe in "${readers[@]}"; do
  for schedule in '' + '^'; do
    echo "checking $exe ($schedule)" >&2
    compare_case number s ne : % "$schedule@"
    compare_case number s ne : %4 "$schedule@"
    compare_case all --by s s ne : '*' "$schedule#"
    compare_case distinct --by s s ne : n "$schedule#d"
    compare_case distinct10 --by s s ne : n "$schedule#d8:10"
    compare_case all10 --by s s ne : '*4' "$schedule#10"
    compare_case pairs10 --by s s ne : n "$schedule#c10"
  done
done
[[ $checked == 147 ]]
echo "$count different keys from $examples examples ($sets equal-hash groups), two traces and $checked full or ranked answers checked against DuckDB"
