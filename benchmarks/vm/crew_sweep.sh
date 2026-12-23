#!/bin/bash
# Uninstrumented readers and one warm CLI. Keep output checks, thread-budget
# changes, cgroup snapshots and all query setup outside the measured intervals.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/clock.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
side=$1 rounds=$2; shift 2
[[ $side == a || $side == b ]]
((rounds>=6 && rounds%6==0))
engines=(crew-four duck4 crew-six duck6 direct-index-next duck8)
seats=(0 1 5 2 4 3)
for e in crew-four crew-six direct-index-next; do
  cp "/binset/$e" "$tmp/"
  sha256sum "$tmp/$e" >&2
done
sha256sum ./duckdb >&2
clock_start
coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -noheader -csv 2>&1; }
input=${DB[1]} output=${DB[0]} pid=$DB_PID

sample() {
  local k v rest f attempt
  local last_faults=${faults:-0} last_major=${major:-0}
  local -a fields
  cpu=0 kernel=0 blocked=0 major=0 io=0 faults=0
  while read -ra fields; do
    for f in "${fields[@]}"; do
      if [[ $f == rbytes=* ]]; then io=$((io+${f#rbytes=})); fi
    done
  done </sys/fs/cgroup/io.stat
  while read -r k v rest; do
    case $k in
      usage_usec) cpu=$v ;;
      system_usec) kernel=$v ;;
      throttled_usec) blocked=$v ;;
    esac
  done </sys/fs/cgroup/cpu.stat
  # Read failures can otherwise silently turn a cumulative counter
  # into a zero. Retry only the snapshot, outside the query timer.
  for attempt in 1 2 3 4; do
    faults= major=
    while read -r k v rest; do
      case $k in pgmajfault) major=$v ;; pgfault) faults=$v ;; esac
    done </sys/fs/cgroup/memory.stat
    if [[ $faults =~ ^[0-9]+$ && $major =~ ^[0-9]+$ ]] &&
       ((faults>0 && faults>=last_faults && major>=last_major)); then
      return 0
    fi
    echo "retrying counters $item $r $e $attempt faults=${faults:-missing} major=${major:-missing}" >&2
  done
  return 1
}

echo case,round,position,engine,us,cpu,kernel,blocked,read,major,faults
for item in "$@"; do
  if [[ $item == check-* ]]; then alternate_setup "$item"; else scan_setup "$item"; fi
  for ((r=0;r<=rounds;r++)); do
    for ((k=0;k<6;k++)); do
      j=$((r-1))
      if [[ $side == b ]]; then j=$((rounds-r)); fi
      seat=$k
      if [[ $side == b ]]; then seat=$((5-k)); fi
      e=${engines[(j+6+seats[seat])%6]}
      if [[ $e == duck* ]]; then
        threads=${e#duck}
        printf "SET threads=%s; SELECT current_setting('threads');\n" "$threads" >&"$input"
        read -r -t 90 line <&"$output"
        [[ $line == "$threads" ]]
        echo "threads $item $r $k $line" >&2
      fi
      sample
      u=$cpu s=$kernel b=$blocked m=$major i=$io f=$faults
      clock_now
      start=$stamp
      if [[ $e == duck* ]]; then
        printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
        read -r -t 120 line <&"$output"
        [[ $line == DONE ]] || { echo "$line" >&2; exit 1; }
      else
        "$tmp/$e" "${args[@]}" >"$tmp/actual"
      fi
      clock_now
      elapsed=$((stamp-start))
      ((elapsed>0))
      sample
      if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
      if ((r==0 && k==0)); then
        cp "$tmp/actual" "$tmp/ref"
        [[ -s $tmp/ref ]]
        echo "oracle $item $(sha256sum <"$tmp/ref")" >&2
      else
        cmp "$tmp/ref" "$tmp/actual"
      fi
      echo "$item,$r,$k,$e,$elapsed,$((cpu-u)),$((kernel-s)),$((blocked-b)),$((io-i)),$((major-m)),$((faults-f))"
    done
  done
done
printf '.quit\n' >&"$input"
wait "$pid"
clock_stop
