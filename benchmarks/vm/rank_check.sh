#!/bin/bash
# Run in the Apple guest. Verify the entire output, including after overflow.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/probes-*.parquet "$tmp/"
./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(k),count(*) FROM read_parquet('$tmp/probes-*.parquet') WHERE k<>'' GROUP BY k;" | sort >"$tmp/oracle"
awk -F, '{s+=$2} END{exit !(NR==27 && s==3024)}' "$tmp/oracle"
for exe in ${READERS:-v32 group-word group-wide group-tag group-tag-eq group-8m group-16m mix-8m mix-16m mix-32m group-local mix-local}; do
  cp "/binset/$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe" ./duckdb >&2
  for mode in '+#' '^#'; do
    "$tmp/$exe" --by k k ne : '*' "$mode" "$tmp"/probes-*.parquet | sort >"$tmp/result"
    cmp "$tmp/oracle" "$tmp/result"
    echo "$exe $mode matched all 27 keys and 3024 selected rows"
  done
done
