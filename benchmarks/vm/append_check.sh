#!/bin/bash
# Exercise the ordinary append, last cache line, overflow and replay.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(append-{fall,stream,ahead,small})
witnesses=(append-{tail,inner,spill,replay})
for exe in "${readers[@]}" "${witnesses[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
matches=0
rejected=0
for item in pairs-runs pairs-shuffled; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  # A minimum of 65,537 distinct pairs guarantees that 64 partitions
  # of 16 KiB cannot hold all of them. Both orders must enter fallback.
  awk -F, '{n+=$2} END {print n,"distinct pairs"; exit !(n>65536)}' "$tmp/ref"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in '' + '^'; do
    args[mode]="$sched#d"
    for exe in "${readers[@]}" "${witnesses[@]}"; do
      status=0
      timeout 90 "$tmp/$exe" "${args[@]}" | cat >"$tmp/out" || status=$?
      if [[ -n $sched && " ${witnesses[*]} " == *" $exe "* ]]; then
        [[ $status == 2 && ! -s $tmp/out ]] || { echo "$item $sched $exe missed $status"; exit 1; }
        rejected=$((rejected+1))
        echo "$item $sched $exe witnessed"
      else
        [[ $status == 0 ]] || { echo "$item $sched $exe rejected $status"; exit 1; }
        canonicalize_rank "$tmp/out"
        cmp "$tmp/ref" "$tmp/out"
        matches=$((matches+1))
        echo "$item $sched $exe all groups $(sha256sum <"$tmp/out")"
      fi
    done
  done
done
[[ $matches == 32 && $rejected == 16 ]]
echo "$matches complete results and $rejected deliberate stops"
