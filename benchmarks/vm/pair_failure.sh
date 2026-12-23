#!/bin/bash
# A failed child after it has written counts invalidates the complete query.
set -euo pipefail
export HOME=/tmp LC_ALL=C ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${READER:?}" "$tmp/reader"
cp /binset/pairs44-late "$tmp/fail"
sha256sum "$tmp"/{reader,fail} ./duckdb
for item in report-Q9-8 report-Q11-8 report-Q14-8; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  for mode in '+#d10' '^#d10'; do
    for ((i=0;i<${REPEATS:-8};i++)); do
      timeout 30 "$tmp/reader" "${args[@]/+#d10/$mode}" >"$tmp/out"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/out" "$tmp/ref"
      status=0
      timeout 30 "$tmp/fail" "${args[@]/+#d10/$mode}" >"$tmp/err" || status=$?
      [[ $status == 2 && ! -s $tmp/err ]] || { echo "$item $mode failed with $status"; exit 1; }
    done
    echo "$item $mode ${REPEATS:-8} complete matches and ${REPEATS:-8} late rejections"
  done
done
