#!/bin/bash
# Test transport only. Each line binds one dimension (or - for none)
# and an ordered list of fixture basenames. SQL is a single argument.
set -euo pipefail
export LC_ALL=C
cd "$1"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp reader "$tmp/reader"
while IFS=$'\t' read -r dim paths sql; do
  if [[ $dim == - ]]; then dim=; fi
  IFS=, read -ra files <<<"$paths"
  code=0
  "$tmp/reader" --sql "$sql" '' "$dim" "${files[@]}" </dev/null >"$tmp/result" || code=$?
  printf '%s:' "$code"
  od -An -tx1 -v "$tmp/result" | tr -d ' \n'
  printf '\n'
done < cases.tsv
