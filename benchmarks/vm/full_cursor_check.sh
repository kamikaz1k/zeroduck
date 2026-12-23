#!/bin/bash
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in full-{stock,recent,small,sample,hit,hot,real,used}; do
  cp "/binset/$exe" "$tmp/"
done
sha256sum ./duckdb "$tmp"/*
for item in pairs-shuffled pairs-quantity; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in + '^'; do
    args[mode]="$sched#d"
    readers=(full-stock full-recent)
    if [[ $item == pairs-shuffled ]]; then
      # 256 KiB total is available in the restricted pair logs. The full
      # logs should not be exhausted by this small input.
      readers+=(full-small full-sample full-real full-used)
      detectors=(full-hit full-hot)
    else
      detectors=(full-real full-used)
    fi
    for reader in "${readers[@]}"; do
      timeout 90 "$tmp/$reader" "${args[@]}" >"$tmp/out"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/ref" "$tmp/out"
      echo "$item $sched $reader matched every group $(sha256sum <"$tmp/out")"
    done
    for reader in "${detectors[@]}"; do
      code=0
      timeout 90 "$tmp/$reader" "${args[@]}" >"$tmp/out" || code=$?
      [[ $code == 2 && ! -s $tmp/out ]] || { echo "$item $reader marker missing status=$code"; exit 1; }
      echo "$item $sched $reader reused a retired cursor"
    done
  done
done
