#!/bin/bash
# Collect events from diagnostics only. Every sample must still match DuckDB.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb >&2
echo case,reader,repeat,worker,submitted,hits,misses,bypass,logged,full,blocks,charged,partition_bytes
for item in ${CASES:-pairs-runs pairs-shuffled pairs-taxi pairs-regions pairs-engine pairs-counter pairs-refresh report-Q9-8 report-Q9-100 report-Q11-100 report-Q14-100 pairs-quantity}; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  echo "$item $(sha256sum <"$tmp/ref")" >&2
  for ((i=1;i<=${REPEATS:-3};i++)); do
    for exe in "$@"; do
      timeout 90 "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/raw"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/ref" "$tmp/out"
      # The reducer can return to the same parent checkpoint. No events
      # can be added then and no reservation length may change.
      size=$(wc -c <"$tmp/raw")
      if [[ $size == 2048 ]]; then
        head -c1024 "$tmp/raw" >"$tmp/first"
        tail -c1024 "$tmp/raw" | cmp "$tmp/first" -
      elif [[ $size != 1024 ]]; then
        echo "$item $exe $i unexpected event dump of $size bytes" >&2
        exit 1
      fi
      od -An -N1024 -v -tu8 -w64 "$tmp/raw" | awk -v prefix="$item,$exe,$i" '
        NF!=8 { bad=1 }
        NR<=8 { row[NR]=prefix "," NR-1; for(i=1;i<=8;i++) row[NR]=row[NR] "," $i }
        NR>8 { for(i=1;i<=8;i++) lengths=lengths (lengths ? " " : "") $i }
        END {
          if (NR!=16 || bad) exit 1
          for(i=1;i<=8;i++) print row[i] "," (i==1 ? lengths : "")
        }'
    done
  done
done
