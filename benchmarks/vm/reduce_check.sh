#!/bin/bash
# Make the local reducer exhaust its probe budget, then check all answers.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if (($#)); then
  readers=("$@")
else
  readers=(v47 reduce-index reduce-offset reduce-index-clash reduce-offset-clash reduce-small reduce-spill)
fi
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
for item in pairs-runs pairs-shuffled; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/answer"
  canonicalize_rank "$tmp/answer"
  # Even spread across all 64 partitions, this cannot fit in 128
  # positions per partition. The local detector must see overflow.
  awk -F, '{n+=$2} END{print n,"distinct pairs";exit !(n>128*64)}' "$tmp/answer"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in '' + '^'; do
    args[mode]="$sched#d"
    for exe in "${readers[@]}"; do
      echo "$item $exe $sched#d" >&2
      # Subprocesses close the pipe on exit even if a detecting parent
      # has already stopped. Wait for them before running the next test.
      status=0
      timeout 120 "$tmp/$exe" "${args[@]}" | cat >"$tmp/actual" || status=$?
      if [[ ( $exe == reduce-spill || $exe == carry-spill ) && -n $sched ]]; then
        [[ $status == 2 && ! -s $tmp/actual ]] || { echo "missed overflow $status"; exit 1; }
        echo "$item $sched detected 128-probe overflow"
      else
        [[ $status == 0 ]] || { echo "unexpected rejection $status"; exit 1; }
        canonicalize_rank "$tmp/actual"
        cmp "$tmp/answer" "$tmp/actual"
        echo "$item $exe $sched#d matched all groups $(sha256sum <"$tmp/actual")"
      fi
    done
  done
done
