#!/bin/bash
# Complete unordered group comparison. Keep this outside latency runs.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/real
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
canonical() { sort -S 32M -T /tmp | tee >(wc -l >&2) | sha256sum; }
for col in RegionID MobilePhoneModel SearchPhrase; do
  key="'0x'||hex($col)"
  where="$col<>''::BLOB"
  pred=(--by "$col" "$col" ne :)
  if [[ $col == RegionID ]]; then
    key=$col
    where=true
    pred=(RegionID nn 0)
  fi
  sql="SELECT $key,count(DISTINCT UserID) FROM read_parquet([${files%,}]) WHERE $where GROUP BY $col;"
  echo "$col"
  expected=$(/bench/duckdb -batch -csv -noheader -c "SET threads=8; $sql" | canonical)
  echo "DuckDB $expected"
  for mode in '+#d' '^#d'; do
    actual=$(/bench/${CLICK_READER:-table} "${pred[@]}" UserID "$mode" "${paths[@]}" | canonical)
    echo "$mode $actual"
    [[ $actual == "$expected" ]]
  done
done
for input in 8 100; do
  if ((input==100)); then paths=(hits/*.parquet); fi
  printf -v files "'%s'," "${paths[@]}"
  for col in UserID SearchPhrase; do
    pred=(nn 0)
    if [[ $col == SearchPhrase ]]; then pred=(starts_with :); fi
    expected=$(/bench/duckdb -batch -csv -noheader -c "SET threads=8; SELECT count(DISTINCT $col) FROM read_parquet([${files%,}]);")
    for mode in '+@' '^@'; do
      actual=$(/bench/${CLICK_READER:-table} "$col" "${pred[@]}" '%' "$mode" "${paths[@]}")
      echo "$input $col $mode DuckDB=$expected ZeroLang=$actual"
      [[ $actual == "$expected" ]]
    done
  done
done
