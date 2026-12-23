#!/bin/bash
# Separately from latency trials, measure the guest CPU/fault cost of each
# completed process tree. Linux cutime/cstime include waited-for descendants.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
read -ra cases <<<"${CASES:-users8 users100 phrases100 top100}"
hz=$(getconf CLK_TCK)
source /scripts/vm/clock.sh
clock_start
for engine in "$@"; do
  cp "/binset/$engine" "$tmp/$engine"
  sha256sum "$tmp/$engine" >&2
done
read_bytes() {
  bytes=0
  if [[ -r /sys/fs/cgroup/io.stat ]]; then
    while read -ra fields; do
      for field in "${fields[@]}"; do
        if [[ $field == rbytes=* ]]; then bytes=$((bytes+${field#rbytes=})); fi
      done
    done </sys/fs/cgroup/io.stat
  else bytes=-1; fi
}
echo case,round,engine,us,hz,child_user_ticks,child_sys_ticks,child_minor,child_major,cgroup_read_bytes
for item in "${cases[@]}"; do
  if [[ $item == check-* ]]; then
    source /scripts/vm/alternate_cases.sh
    alternate_setup "$item"
  else
    scan_setup "$item"
  fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; fi
  for ((r=0;r<=${ROUNDS:-4};r++)); do
    for engine in "$@"; do
      read_bytes; prev=$bytes
      read -ra before <"/proc/$BASHPID/stat"
      clock_now
      start=$stamp
      "$tmp/$engine" "${args[@]}" >"$tmp/actual"
      clock_now
      elapsed=$((stamp-start))
      ((elapsed>0))
      read -ra after <"/proc/$BASHPID/stat"
      read_bytes
      if ((bytes>=0)); then bytes=$((bytes-prev)); fi
      if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
      cmp "$tmp/oracle" "$tmp/actual"
      echo "$item,$r,$engine,$elapsed,$hz,$((after[15]-before[15])),$((after[16]-before[16])),$((after[10]-before[10])),$((after[12]-before[12])),$bytes"
    done
  done
done
clock_stop
