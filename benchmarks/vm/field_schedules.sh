#!/bin/bash
# Use a pinned reader and the release CLI as controls. No profiling during timings.
set -euo pipefail
export LC_ALL=C HOME=/tmp
if [[ $1 == control ]]; then cd /tmp/parquet; export ORIGINAL=/host/hits; else export ORIGINAL=$PWD/hits; fi
if [[ ${HOST_HITS:-0} == 1 ]]; then export ORIGINAL=/host/hits; fi
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
resources() {
  local a b line field
  io=0 cpu=0 blocked=0 major=0 rss=0 anon=0 cached=0
  while read -ra line; do
    for field in "${line[@]}"; do
      if [[ $field == rbytes=* ]]; then io=$((io+${field#rbytes=})); fi
    done
  done </sys/fs/cgroup/io.stat
  while read -r a b; do
    case $a in usage_usec) cpu=$b ;; throttled_usec) blocked=$b ;; esac
  done </sys/fs/cgroup/cpu.stat
  while read -r a b; do
    case $a in pgmajfault) major=$b ;; file) cached=$b ;; anon) anon=$b ;; esac
  done </sys/fs/cgroup/memory.stat
  while read -r a b field; do
    if [[ $a == VmRSS: ]]; then rss=$((1024*b)); fi
  done <"/proc/$pid/status"
}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${BASELINE:-v31}" "$tmp/table"
engines=(table duck)
for exe in "${@:2}"; do cp /binset/"$exe" "$tmp/$exe"; engines+=("$exe"); done
sha256sum "$tmp/table" ./duckdb >&2
for exe in "${@:2}"; do sha256sum "$tmp/$exe" >&2; done
source /scripts/vm/clock.sh
clock_start
if [[ ${SCHEDULES:-0} == 1 ]]; then
  group_reader=${GROUP_READER:-table}
  [[ " ${engines[*]} " == *" $group_reader "* && -f "$tmp/$group_reader" ]]
  echo "rowgroups $group_reader" >&2
  engines+=(rowgroups)
fi
# Supplemental comparisons can balance the previous engine as well as
# position. Each block includes the predecessor supplied by warmup, so
# it must finish on the same engine to repeat cleanly.
if [[ ${CROSSOVER:-0} == 1 ]]; then
  case ${#engines[@]} in
    3) plan=(120 201 012 021 210 102) ;;
    4) plan=(0123 1032 3201 2310 2130 1203 0321 3012 3102 1320 2031 0213) ;;
    5) plan=(12340 23401 34012 40123 01234 30241 02413 24130 41302 13024
             03142 31420 14203 42031 20314 21043 10432 04321 43210 32104) ;;
    *) echo 'Balanced comparisons require 3, 4 or 5 engines' >&2; exit 2 ;;
  esac
  ((${ROUNDS:-6}>0 && ${ROUNDS:-6}%${#plan[@]}==0)) ||
    { echo "Use complete blocks of ${#plan[@]} rounds" >&2; exit 2; }
  echo "CROSSOVER ${plan[*]}" >&2
fi
echo case,round,position,engine,us
if [[ ${RESOURCES:-0} == 1 ]]; then
  echo usage,case,round,position,engine,us,cpu_us,throttled_us,read_bytes,major,duck_rss,anon,file >&2
fi
cases=(original37 original38 Q37 Q38 {many,spread,URL,Title}-{dense,sparse}-{NONE,SNAPPY}-group)
if [[ ${ALL:-0} == 1 ]]; then cases=("${scan_cases[@]}"); fi
if [[ -n ${CASES:-} ]]; then read -ra cases <<<"$CASES"; fi
for item in "${cases[@]}"; do
  alternate_setup "$item"
  [[ ${SCHEDULES:-0} == 1 && ${#files[@]} == 8 && $group_reader == table ]]
  if [[ ${REVERSE_FILES:-0} == 1 ]]; then
    printf -v before "'%s'," "${files[@]}"
    offset=$((${#args[@]}-${#files[@]}))
    for ((j=0;j<${#files[@]};j++)); do
      [[ ${args[offset+j]} == "${files[j]}" ]]
      args[offset+j]=${files[7-j]}
    done
    printf -v after "'%s'," "${args[@]:offset}"
    [[ $sql == *"${before%,}"* ]]
    sql=${sql/"${before%,}"/"${after%,}"}
    [[ $sql == *"${after%,}"* ]]
  fi
  if [[ ${SCHEDULES:-0} == 1 ]]; then
    group_args=("${args[@]}")
    mode=$((${#args[@]}-${#files[@]}-1))
    [[ $mode -ge 0 && ${args[mode]} =~ ^\+(@|#[cd]?[0-9]*)$ ]]
    group_args[mode]="^${args[mode]:1}"
    echo "field_order $item ${args[mode]} ${group_args[mode]} ${args[mode+1]} ${args[mode+8]}" >&2
  fi
  "$tmp/table" "${args[@]}" >"$tmp/ref"
  if ((rank_field)); then canonicalize_rank "$tmp/ref"; fi
  echo "$item $(sha256sum <"$tmp/ref")" >&2
  coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader 2>&1; }
  input=${DB[1]} output=${DB[0]} pid=$DB_PID
  printf "SET threads=8; SELECT current_setting('threads');\n" >&"$input"
  read -r -t 90 line <&"$output"; [[ $line == 8 ]]
  for ((r=0;r<=${ROUNDS:-6};r++)); do
    order=
    if [[ ${CROSSOVER:-0} == 1 && $r != 0 ]]; then order=${plan[(r-1)%${#plan[@]}]}; fi
    for ((k=0;k<${#engines[@]};k++)); do
      if [[ -n $order ]]; then e=${engines[${order:k:1}]}; else e=${engines[(r+k)%${#engines[@]}]}; fi
      bin=$tmp/$e
      if [[ ${DROP_INPUTS:-0} == 1 ]]; then
        # Ask the kernel to release clean cache pages of these staged
        # benchmark files only. No system-wide cache or device settings.
        for file in "${files[@]}"; do
          [[ $file == /store/parquet/hits/*.parquet && -f $file ]]
          dd if="$file" of=/dev/null count=0 iflag=nocache status=none
        done
      fi
      if [[ ${RESOURCES:-0} == 1 ]]; then
        resources
        before_io=$io before_cpu=$cpu before_blocked=$blocked before_major=$major
      fi
      clock_now
      start=$stamp
      if [[ $e == duck ]]; then
        printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
        read -r -t 90 line <&"$output"
        [[ $line == DONE ]] || { echo "$line" >&2; exit 1; }
      elif [[ $e == rowgroups ]]; then
        "$tmp/$group_reader" "${group_args[@]}" >"$tmp/actual"
      else
        "$bin" "${args[@]}" >"$tmp/actual"
      fi
      clock_now
      elapsed=$((stamp-start))
      ((elapsed>0))
      if [[ ${RESOURCES:-0} == 1 ]]; then
        resources
        echo "usage,$item,$r,$k,$e,$elapsed,$((cpu-before_cpu)),$((blocked-before_blocked)),$((io-before_io)),$((major-before_major)),$rss,$anon,$cached" >&2
      fi
      if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
      cmp "$tmp/ref" "$tmp/actual"
      echo "$item,$r,$k,$e,$elapsed"
    done
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
done
clock_stop
