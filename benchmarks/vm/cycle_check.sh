#!/bin/bash
# All old instruction sequences here contain a fail-stop alignment guard.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in cycle-{start,ready,check,guard,before,prior}; do
  cp /binset/"$exe" "$tmp/"
done
sha256sum ./duckdb "$tmp"/*
for item in pairs-runs pairs-shuffled pairs-taxi pairs-quantity report-Q9-8 report-Q11-8 report-Q14-8; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  canonicalize_rank "$tmp/oracle"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in + '^'; do
    args[mode]="$sched${args[mode]:1}"
    if [[ $item == pairs-runs ]]; then
      for broken in cycle-before cycle-prior; do
        code=0
        timeout 30 "$tmp/$broken" "${args[@]}" >"$tmp/out" || code=$?
        [[ $code == 2 && ! -s $tmp/out ]] || { echo "$broken $sched guard returned $code"; exit 1; }
        echo "$item $sched $broken misaligned base detected before cache access"
      done
    fi
    for exe in cycle-{start,ready,check,guard}; do
      timeout 90 "$tmp/$exe" "${args[@]}" >"$tmp/out"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/oracle" "$tmp/out"
      echo "$item $sched $exe aligned, all output matched $(sha256sum <"$tmp/out")"
    done
  done
done
