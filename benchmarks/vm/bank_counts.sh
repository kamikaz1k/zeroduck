#!/bin/bash
# Untimed. Count probes, tag checks and resolved keys in the three banks.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe" >&2
done
sha256sum ./duckdb >&2
default='short-collisions-exact self-hot-group self-many-group exact-Title-8 exact-URL-8 phrases8 top8 phrases100 top100 report-Q14-100 report-Q15-100 large-8-exact large-17-exact'
echo case,engine,repeat,worker,bank,probes,empty,tags,lengths,published,resolved
for item in ${CASES:-$default}; do
  # Only primary scans. A masked page helper can share the owner's result slot.
  case "$item" in
    short-*|large-*|self-*|exact-*|rank-*|phrases*|top*|report-Q14-*|report-Q15-*) scan_setup "$item" ;;
    check-country|check-minor|check-pages|check-original|check-titles|check-campaign|check-visitors)
      source /scripts/vm/alternate_cases.sh
      alternate_setup "$item" ;;
    *) exit 2 ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; fi
  echo "$item $(sha256sum <"$tmp/oracle")" >&2
  for ((r=1;r<=${REPEATS:-3};r++)); do
    for exe in "$@"; do
      timeout 120 "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
      if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
      cmp "$tmp/out" "$tmp/oracle"
      bytes=$(wc -c <"$tmp/trace")
      if [[ ( $item == report-Q14-* || $item == check-visitors ) && $bytes == 4096 ]]; then
        head -c 2048 "$tmp/trace" >"$tmp/first"
        tail -c 2048 "$tmp/trace" | cmp - "$tmp/first"
        mv "$tmp/first" "$tmp/trace"
      fi
      [[ $(wc -c <"$tmp/trace") == 2048 ]]
      od -tu8 -An -w64 -v "$tmp/trace" | awk -v p="$item,$exe,$r" '
        NF!=8 || $7 || $8 || $2+$3>$1 || $4>$3 || $5>$2 || $5>$6 || $6>$5+$4 { bad=1 }
        { printf "%s,%d,%d",p,int((NR-1)/4),(NR-1)%4
          for (i=1; i<=6; i++) printf ",%s",$i
          print "" }
        END { if (bad || NR!=32) exit 1 }'
    done
  done
done
