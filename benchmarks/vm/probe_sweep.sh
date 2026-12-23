#!/bin/bash
# One persistent DuckDB CLI. Each engine visits every query once before
# the next engine starts. Keep all preparation and comparison outside calls.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/clock.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
reader=$1 rounds=$2
shift 2
[[ $reader =~ ^[a-zA-Z0-9-]+$ && $rounds =~ ^[1-9][0-9]*$ ]]
(($#>0 && rounds%2==0))
cases=("$@")
cp "/binset/$reader" "$tmp/table"
sha256sum "$tmp/table" ./duckdb >&2
clock_start
coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader 2>&1; }
input=${DB[1]} output=${DB[0]} pid=$DB_PID
printf "SET threads=8; SELECT current_setting('threads');\n" >&"$input"
read -r -t 90 line <&"$output"
[[ $line == 8 ]]

sample() {
  local key value rest field
  io=0 cpu=0 blocked=0 major=0 rss=0 anon=0 cached=0
  while read -ra fields; do
    for field in "${fields[@]}"; do
      if [[ $field == rbytes=* ]]; then io=$((io+${field#rbytes=})); fi
    done
  done </sys/fs/cgroup/io.stat
  while read -r key value; do
    case $key in usage_usec) cpu=$value ;; throttled_usec) blocked=$value ;; esac
  done </sys/fs/cgroup/cpu.stat
  while read -r key value; do
    case $key in pgmajfault) major=$value ;; file) cached=$value ;; anon) anon=$value ;; esac
  done </sys/fs/cgroup/memory.stat
  while read -r key value rest; do
    if [[ $key == VmRSS: ]]; then rss=$((1024*value)); fi
  done <"/proc/$pid/status"
}

echo case,round,position,engine,us
source /scripts/vm/query_pressure.sh
source /scripts/vm/work_probe.sh
echo usage,case,round,position,engine,us,cpu_us,throttled_us,read_bytes,major,duck_rss,anon,file >&2
engines=(table duck)
for ((pass=0;pass<=rounds;++pass)); do
  for ((seat=0;seat<2;++seat)); do
    engine=${engines[(pass+seat)%2]}
    for item in "${cases[@]}"; do
      [[ $item =~ ^[a-zA-Z0-9_-]+$ ]]
      scan_setup "$item"
      fixed_sample before
      pressure_sample before
      sample
      before_io=$io before_cpu=$cpu before_blocked=$blocked before_major=$major
      clock_now
      start=$stamp
      if [[ $engine == duck ]]; then
        printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
        read -r -t 90 line <&"$output"
        [[ $line == DONE ]] || { echo "$line" >&2; exit 1; }
      else
        "$tmp/table" "${args[@]}" >"$tmp/actual"
      fi
      clock_now
      elapsed=$((stamp-start))
      ((elapsed>0))
      sample
      pressure_sample after
      fixed_sample after
      if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
      if ((pass==0 && seat==0)); then
        cp "$tmp/actual" "$tmp/ref-$item"
        echo "$item $(sha256sum <"$tmp/actual")" >&2
      else
        cmp "$tmp/ref-$item" "$tmp/actual"
      fi
      echo "usage,$item,$pass,$seat,$engine,$elapsed,$((cpu-before_cpu)),$((blocked-before_blocked)),$((io-before_io)),$((major-before_major)),$rss,$anon,$cached" >&2
      echo "$item,$pass,$seat,$engine,$elapsed"
    done
  done
done
printf '.quit\n' >&"$input"
wait "$pid"
clock_stop
