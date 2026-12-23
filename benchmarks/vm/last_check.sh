#!/bin/bash
# A reference guard compares both hash loops even when the output groups match.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for bin in last-{one,audit,wrong}; do cp /binset/"$bin" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
for item in short-be15-exact short-le15-group short-be16-exact short-le16-group \
            short-variable-exact short-collisions-exact equal-none-border-exact \
            equal-snappy-longer-group phrases8 top8 report-Q14-8 report-Q15-8 \
            exact-Title-8 exact-URL-8; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  if ((rank_field)); then canonicalize_rank "$tmp/ref"; fi
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  [[ ${args[mode]} == +* ]]
  for sched in + '^'; do
    args[mode]="$sched${args[mode]:1}"
    for bin in last-one last-audit last-wrong; do
      status=0
      timeout 60 "$tmp/$bin" "${args[@]}" >"$tmp/out" || status=$?
      if [[ $bin == last-wrong && $item != short-??15-* ]]; then
        [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "$item $sched $bin status $status"; exit 1; }
        echo "$item $sched detected hash mismatch before output"
      else
        [[ $status == 0 ]]
        if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
        cmp "$tmp/out" "$tmp/ref"
        echo "$item $sched $bin matched $(sha256sum <"$tmp/ref" |cut -c1-64)"
      fi
    done
  done
done
