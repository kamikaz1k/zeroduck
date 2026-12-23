#!/bin/bash
# Keep only one ZeroLang process resident. Each block contains two whole lists.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
source /scripts/vm/clock.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
case "$1" in
  a) seats=(0 1 5 2 4 3) ;;
  b) seats=(3 4 2 5 1 0) ;;
  *) exit 2 ;;
esac
shift
engines=(duck v47)
for i in 1 2 3 4; do
  [[ $1 =~ ^channel-[a-z0-9-]+$ ]]
  engines+=("$1")
  shift
done
queries=("$@")
last=${queries[-1]}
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

duck_query() {
  local reply
  printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
  read -r -t 120 reply <&"$output"
  [[ $reply == DONE ]] || { echo "$reply" >&2; exit 1; }
}

resources() {
  local k v rest field attempt
  local last_faults=${faults:-0} last_major=${major:-0}
  local -a fields
  faults=0 major=0 cpu=0 kern=0 io=0
  for attempt in 1 2 3 4; do
    faults= major=
    while read -r k v rest; do
      case $k in
        pgfault) faults=$v ;;
        pgmajfault) major=$v ;;
      esac
    done </sys/fs/cgroup/memory.stat
    if [[ $faults =~ ^[0-9]+$ && $major =~ ^[0-9]+$ ]] &&
       ((faults>0 && faults>=last_faults && major>=last_major)); then
      break
    fi
    echo "retry counters $engine $query_id $attempt faults=${faults:-missing} major=${major:-missing}" >&2
    if ((attempt==4)); then return 1; fi
  done
  while read -r k v rest; do
    case $k in
      usage_usec) cpu=$v ;;
      system_usec) kern=$v ;;
    esac
  done </sys/fs/cgroup/cpu.stat
  while read -ra fields;do
    for field in "${fields[@]}"; do
      if [[ $field == rbytes=* ]];then io=$((io+${field#rbytes=}));fi
    done
  done </sys/fs/cgroup/io.stat
}

# One untimed warmup pass in DuckDB. All measured calls compare against it.
resolve_reclaim_query() {
  if [[ $1 == check-* ]]; then alternate_setup "$1"; else scan_setup "$1"; fi
}
for query_id in "${queries[@]}"; do
  resolve_reclaim_query "$query_id"
  duck_query
  if ((rank_field));then canonicalize_rank "$tmp/actual";fi
  cp "$tmp/actual" "$tmp/ref-$query_id"
  echo "$query_id $(sha256sum <"$tmp/actual")" >&2
done
echo 'block,seat,engine,pass,case,us,stop_us,rss_kib,virtual_kib,cpu_us,kernel_us,read_bytes,faults,major,child_minor,child_major'
for ((block=0;block<6;block++));do
  for ((seat=0;seat<6;seat++));do
    engine=${engines[(block+seats[seat])%6]}
    started=0 child_m=0 child_b=0
    for pass in 1 2; do
      for query_id in "${queries[@]}"; do
        resolve_reclaim_query "$query_id"
        channel_size "${args[@]}"
        resources
        before_cpu=$cpu before_kern=$kern before_io=$io before_major=$major before_faults=$faults
        clock_now
        start=$stamp
        case "$engine" in
          duck) duck_query ;;
          v47) "$tmp/v47" "${args[@]}" >"$tmp/actual" ;;
          channel-*)
            if ((started==0));then
              exec {receive}< <(exec "$tmp/$engine" <"$tmp/request")
              job=$!
              exec {send}>"$tmp/request"
              started=1
            fi
            channel_request "${args[@]}" >&"$send"
            channel_result >"$tmp/actual" ||
              { echo "$block $seat $engine $pass $query_id missing response" >&2;exit 1; }
            ;;
        esac
        clock_now
        elapsed=$((stamp-start))
        ((elapsed>0))
        resources
        resident=0 virtual=0 stop=0 delta_m=-1 delta_b=-1
        case $engine in
          channel-*)
            read -r virtual resident _ <"/proc/$job/statm"
            read -ra stat_fields <"/proc/$job/stat"
            [[ ${stat_fields[0]} == "$job" && ${#stat_fields[@]} -gt 18 ]]
            delta_m=$((stat_fields[10]-child_m))
            delta_b=$((stat_fields[12]-child_b))
            child_m=${stat_fields[10]}
            child_b=${stat_fields[12]}
            ((delta_m>=0 && delta_b>=0))
            ;;
          duck) read -r virtual resident _ <"/proc/$pid/statm" ;;
        esac
        if ((rank_field));then canonicalize_rank "$tmp/actual";fi
        cmp "$tmp/ref-$query_id" "$tmp/actual" >&2 || { echo "$block $engine $pass $query_id mismatch" >&2;exit 1; }
        if [[ $engine == channel-* && $pass == 2 && $query_id == "$last" ]];then
          clock_now
          closing=$stamp
          exec {send}>&-
          wait "$job"
          exec {receive}<&-
          clock_now
          stop=$((stamp-closing))
          ((stop>0))
        fi
        echo "$block,$seat,$engine,$pass,$query_id,$elapsed,$stop,$((resident*4)),$((virtual*4)),$((cpu-before_cpu)),$((kern-before_kern)),$((io-before_io)),$((faults-before_faults)),$((major-before_major)),$delta_m,$delta_b"
      done
    done
  done
done
printf '.quit\n' >&"$input"
wait "$pid"
clock_stop
