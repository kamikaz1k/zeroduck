#!/bin/bash
# Positive dictionary path and exact top results on unmodified shards.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for r in measure-{guard,wide,adjacent,ids,hit,lookup,packed}; do cp /binset/"$r" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
for report in Q9 Q11 Q14 Q15; do
  scan_setup "report-$report-8"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  index=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in + '^'; do
    args[index]="$sched${args[index]:1}"
    for detector in hit lookup packed; do
      code=0
      timeout 20 "$tmp/measure-$detector" "${args[@]}" >"$tmp/out" || code=$?
      if [[ $report == Q15 && $detector == packed ]]; then
        [[ $code == 0 ]]
        canonicalize_rank "$tmp/out"
        cmp "$tmp/ref" "$tmp/out"
      elif [[ $code != 2 || -s $tmp/out ]]; then
        echo "$report $sched $detector returned $code" >&2
        exit 1
      fi
    done
    for reader in measure-{guard,wide,adjacent,ids}; do
      timeout 30 "$tmp/$reader" "${args[@]}" >"$tmp/out"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/ref" "$tmp/out"
    done
    echo "$report $sched detectors and selected results matched $(sha256sum <"$tmp/ref")"
  done
done
