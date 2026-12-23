#!/bin/bash
# Check all bytes, including data produced at the very end of the page.
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /bench/snappy-overlaps
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
sha256sum /bench/runtime-bin/duckdb
files=(ok-*.parquet)
bad=(bad-*.parquet)
[[ ${#files[@]} == 165 && ${#bad[@]} == 48 ]]
/bench/runtime-bin/duckdb -batch -bail -csv -noheader -c "SET threads=8;
  SELECT '0x'||hex(k),count(*) FROM read_parquet('ok-*.parquet') GROUP BY 1" |
  sort >"$tmp/oracle"
cmp expected.txt "$tmp/oracle"
for exe in "$@"; do
  exe=/bench/runtime-bin/$exe
  sha256sum "$exe"
  # Stay below the per-call file limit and combine each rendered key.
  for sched in + '^'; do
    for ((i=0;i<${#files[@]};i+=64)); do
      timeout 40 "$exe" --by k k ne : '*' "$sched#" "${files[@]:i:64}"
    done | awk -F, '{n[$1]+=$2} END {for (k in n) print k "," n[k]}' | sort >"$tmp/result"
    cmp "$tmp/oracle" "$tmp/result"
    for name in "${bad[@]}"; do
      status=0
      timeout 10 "$exe" --by k k ne : '*' "$sched#" "${files[0]}" "$name" >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "$name $sched $status" >&2; exit 1; }
    done
  done
  echo "$exe matched every byte on ${#files[@]} pages against DuckDB and construction, rejected ${#bad[@]} damaged pages under each schedule"
done
