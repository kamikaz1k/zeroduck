#!/bin/bash
# Parent-only timestamps. Check byte answers separately for each instrumented run.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${PROFILE:-rank-clock}" "$tmp/probe"
cp "/binset/${BASELINE:-v42}" "$tmp/reader"
sha256sum "$tmp/probe" "$tmp/reader" ./duckdb >&2
read -ra cases <<<"${CASES:-original37 original38 top8 phrases8 rank-SearchPhrase-32 phrases100 top100}"
echo 'case,round,clock_hz,start,wait,entry,complete'
for item in "${cases[@]}"; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  "$tmp/reader" "${args[@]}" >"$tmp/out"
  cmp "$tmp/ref" "$tmp/out"
  echo "$item $(sha256sum <"$tmp/ref")" >&2
  events=4
  if [[ $item == phrases* || $item == exact-* ]]; then events=2; fi
  for ((r=0;r<=${ROUNDS:-8};r++)); do
    "$tmp/probe" "${args[@]}" >"$tmp/out" 2>"$tmp/clock"
    cmp "$tmp/ref" "$tmp/out"
    [[ $(wc -c <"$tmp/clock") == $((events*32)) ]] || {
      echo "$item expected $events events" >&2; exit 1; }
    # Return sites identify the events independently of their position.
    od -An -tu8 -w32 -v "$tmp/clock" | awk -v key="$item" -v r="$r" -v n="$events" '
      BEGIN {OFS=","; split("11035 11040 11044 11048",pcs," ")}
      { if (($4-4194424)/4!=pcs[NR] || (NR>1 && ($2!=hz || $1<t[NR-1]))) bad=1
        t[NR]=$1; hz=$2 }
      END { if (bad || hz<=0 || NR!=n) exit 1
            print key,r,hz,t[1],t[2],t[3],t[4] }'
  done
done
