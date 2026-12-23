#!/bin/bash
# Diagnostic. Exactly one active ZeroLang session at a time. Complete
# startup and teardown before rotating to another engine.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/clock.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
side=$1
shift
case "$side" in
  a) seats=(0 1 4 2 3) ;;
  b) seats=(3 2 4 1 0) ;;
  *) exit 2 ;;
esac
engines=(duck v47 session-fresh session-keys session-slots)
for exe in "${engines[@]:1}"; do
  cp "/binset/$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe" >&2
done
sha256sum ./duckdb >&2
[[ $(getconf PAGESIZE) == 4096 ]]
mkfifo "$tmp/request"
clock_start
coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader 2>&1; }
input=${DB[1]} output=${DB[0]} pid=$DB_PID
printf "SET threads=8; SELECT current_setting('threads');\n" >&"$input"
read -r -t 90 line <&"$output"
[[ $line == 8 ]]

run_duck() {
  printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
  read -r -t 90 line <&"$output"
  [[ $line == DONE ]] || { echo "$line" >&2; exit 1; }
}

resources() {
  local k v rest
  faults=0 cpu=0 user=0 system=0 major=0
  while read -r k v rest; do
    case $k in
      pgfault) faults=$v ;;
      pgmajfault) major=$v ;;
    esac
  done < /sys/fs/cgroup/memory.stat
  while read -r k v rest; do
    case $k in
      usage_usec) cpu=$v ;;
      user_usec) user=$v ;;
      system_usec) system=$v ;;
    esac
  done < /sys/fs/cgroup/cpu.stat
}

receive() {
  local row
  printf . >&"$send"
  while IFS= read -r -t 90 -u "$receive" row; do
    if [[ $row == . ]]; then return 0; fi
    printf '%s\n' "$row"
  done
  return 1
}

echo 'case,block,position,engine,call,us,stop_us,faults,major,cpu_us,user_us,kernel_us,retained_kib,virtual_kib'
for item in "$@"; do
  scan_setup "$item"
  run_duck
  if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
  cp "$tmp/actual" "$tmp/oracle"
  echo "$item $(sha256sum <"$tmp/oracle")" >&2
  for ((block=0;block<5;block++)); do
    for ((seat=0;seat<5;seat++)); do
      engine=${engines[(block+seats[seat])%5]}
      for ((turn=0;turn<3;turn++)); do
        resources
        old_cpu=$cpu old_user=$user old_system=$system old_faults=$faults old_major=$major
        clock_now
        start=$stamp
        case "$engine" in
          duck) run_duck ;;
          v47) "$tmp/v47" "${args[@]}" >"$tmp/actual" ;;
          session-*)
            if ((turn==0)); then
              exec {receive}< <(exec "$tmp/$engine" "${args[@]}" <"$tmp/request")
              job=$!
              exec {send}>"$tmp/request"
            fi
            receive >"$tmp/actual" || { echo "$item $engine $block $turn missing completion" >&2; exit 1; }
            ;;
        esac
        clock_now
        elapsed=$((stamp-start))
        ((elapsed>0))
        resources
        resident=0 virtual=0 stop=0
        case $engine in
          session-*) read -r virtual resident _ <"/proc/$job/statm" ;;
          duck) read -r virtual resident _ <"/proc/$pid/statm" ;;
        esac
        if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
        cmp "$tmp/oracle" "$tmp/actual" >&2
        if [[ $engine == session-* && $turn == 2 ]]; then
          clock_now
          closing=$stamp
          exec {send}>&-
          wait "$job"
          exec {receive}<&-
          clock_now
          stop=$((stamp-closing))
          ((stop>0))
        fi
        echo "$item,$block,$seat,$engine,$turn,$elapsed,$stop,$((faults-old_faults)),$((major-old_major)),$((cpu-old_cpu)),$((user-old_user)),$((system-old_system)),$((4*resident)),$((4*virtual))"
      done
    done
  done
done
printf '.quit\n' >&"$input"
wait "$pid"
clock_stop
