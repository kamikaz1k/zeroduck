#!/bin/bash
# Verify every group under both schedules. Skip LIMIT and compare canonical CSV.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${READER:-snappy-bytes}" "$tmp/reader"
sha256sum "$tmp/reader" ./duckdb >&2
echo case,groups,rows,sha256
for item in original37 original38; do
  scan_setup "$item"
  sql=${sql/ ORDER BY n DESC LIMIT 10/}
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort -S 128M >"$tmp/oracle"
  for mode in '+#' '^#'; do
    "$tmp/reader" "${args[@]/+#10/$mode}" | sort -S 128M >"$tmp/output"
    cmp "$tmp/oracle" "$tmp/output"
  done
  awk -F, -v q="Q${item#original}" '{n+=$2} END {printf "%s,%d,%d,",q,NR,n}' "$tmp/output"
  sha256sum <"$tmp/output" | cut -d' ' -f1
done
