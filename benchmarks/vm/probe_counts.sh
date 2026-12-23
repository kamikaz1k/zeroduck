#!/bin/bash
# Untimed byte or composite probes and page frequency counts per producer.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in "$@"; do
  cp /binset/"$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe" >&2
done
sha256sum ./duckdb >&2
mode=${COUNTERS:-pair}
case "$mode" in
  pair)
    echo case,engine,repeat,lookups,probes,overflows,tag_hits
    default='composite-wide composite-one composite-hot composite-sparse report-Q15-8 report-Q15-100' ;;
  page)
    echo case,engine,repeat,attempts,fills,conflicts,direct
    default='self-spread-group self-hot-group self-many-group top8 top100' ;;
  tiers)
    echo case,engine,repeat,lookups,probes,second,third
    default='short-collisions-exact phrases8 phrases100 top100 report-Q14-100 report-Q15-100 exact-URL-8 large-8-exact large-12-exact large-17-exact large-27-exact' ;;
  *) exit 2 ;;
esac
if [[ ${TRACE_TIME:-0} == 1 ]]; then
  # Used to correlate scheduling outliers with the *same* invocation's
  # counts. Never mix the instrumented timings with the ordinary trials.
  source /scripts/vm/clock.sh
  clock_start
fi
for item in ${CASES:-$default}; do
  scan_setup "$item"
  if [[ $mode == pair ]]; then [[ $rank_field == 3 ]]; fi
  if [[ $mode == page ]]; then [[ $rank_field == 0 ]]; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; fi
  echo "$item $(sha256sum <"$tmp/oracle")" >&2
  for ((r=1;r<=${REPEATS:-4};r++)); do
    for exe in "$@"; do
      if [[ ${TRACE_TIME:-0} == 1 ]]; then clock_now; start=$stamp; fi
      "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
      if [[ ${TRACE_TIME:-0} == 1 ]]; then
        clock_now
        echo "elapsed,$item,$exe,$r,$((stamp-start))" >&2
      fi
      if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
      cmp "$tmp/out" "$tmp/oracle"
      # Grouped DISTINCT can reach the parent hook twice, on exit
      # from the producers and again after its separate reduction.
      # No byte probes are allowed in the reduction.
      if [[ $mode == tiers && $item == report-Q14-* && $(wc -c <"$tmp/trace") == 512 ]]; then
        head -c 256 "$tmp/trace" >"$tmp/producers"
        tail -c 256 "$tmp/trace" | cmp - "$tmp/producers"
        mv "$tmp/producers" "$tmp/trace"
      fi
      [[ $(wc -c <"$tmp/trace") == 256 ]]
      od -tu8 -An -w32 -v "$tmp/trace" | awk -v p="$item,$exe,$r" -v m="$mode" '
        NF!=4 { bad=1 }
        m=="pair" && ($2<$1 || $3>$1 || $4>$2) { bad=1 }
        m=="page" && $2+$3>$1 { bad=1 }
        m=="tiers" && ($1>$2 || $3>$1 || $4>$3 || $2<$1+4*($3+$4)) { bad=1 }
        { for(i=1;i<=4;i++) a[i]+=$i }
        END {
          if (bad || NR!=8) exit 1
          printf "%s,%.0f,%.0f,%.0f,%.0f\n",p,a[1],a[2],a[3],a[4]
        }'
    done
  done
done
if [[ ${TRACE_TIME:-0} == 1 ]]; then clock_stop; fi
