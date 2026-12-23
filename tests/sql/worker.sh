#!/bin/bash
# Included with controlled test fixtures only. Report the exit status and
# complete output of each invocation, even CSV with literal CR/LF and quotes.
set -euo pipefail
export LC_ALL=C
cd "$1"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp reader "$tmp/reader"
while IFS=$'\t' read -r folder sql; do
  files=("$folder"/*.parquet)
  [[ -f ${files[0]} ]]
  code=0
  "$tmp/reader" --sql "$sql" '' '' "${files[@]}" </dev/null >"$tmp/result" || code=$?
  printf '%s:' "$code"
  od -An -tx1 -v "$tmp/result" | tr -d ' \n'
  printf '\n'
done < cases.tsv
