#!/bin/bash
set -euo pipefail
export LC_ALL=C
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
source /scripts/vm/clock.sh
clock_start
for ((i=0;i<501;i++)); do
  clock_now
  start=$stamp
  clock_now
  echo "$((stamp-start))"
done >"$tmp/pairs"
sort -n "$tmp/pairs" | awk 'NR==1 {if($1<=0)exit 1; print "min_us",$1} NR==251{print "median_us",$1} NR==496{print "p99_us",$1}'
clock_now
start=$stamp
sleep 0.100
clock_now
echo "elapsed_us_after_100ms_sleep $((stamp-start))"
((stamp-start>=100000 && stamp-start<2000000))
clock_stop
