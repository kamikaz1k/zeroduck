#!/bin/bash
# The detector exits with status two only if Linux prepared at least one range.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for reader in log-hint64 log-hint-fail log-hint-hit; do
  cp "/binset/$reader" "$tmp"
done
sha256sum ./duckdb "$tmp"/*
for item in report-Q9-8 pairs-taxi pairs-shuffled; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/expected"
  canonicalize_rank "$tmp/expected"
  idx=$(("${#args[@]}"-"${#files[@]}"-1))
  [[ ${args[idx]} == +* ]]
  for order in + '^'; do
    args[idx]="$order${args[idx]:1}"
    for reader in log-hint64 log-hint-fail; do
      timeout 60 "$tmp/$reader" "${args[@]}" >"$tmp/result"
      canonicalize_rank "$tmp/result"
      cmp "$tmp/result" "$tmp/expected"
    done
    code=0
    timeout 60 "$tmp/log-hint-hit" "${args[@]}" >"$tmp/result" || code=$?
    [[ $code == 2 && ! -s "$tmp/result" ]] ||
      { echo "No successful hint on $item $order, status $code"; exit 1; }
    echo "$item $order successful hint, forced EINVAL matched $(sha256sum <"$tmp/expected")"
  done
done
