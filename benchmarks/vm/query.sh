#!/bin/bash
# Compare the two existing binaries and collect DuckDB's own CPU timer.
set -euo pipefail
export LC_ALL=C HOME=/tmp
rt=$1
variant=$2
block=$3
if [[ $rt == apple ]]; then cd /store/parquet; else cd /tmp/parquet; fi
source /scripts/runtime_cases.sh
export ORIGINAL=${ORIGINAL:-$PWD/hits}
root=$PWD
[[ ${SOURCE:-disk} == host ]] && cd /host
echo "rt,variant,block,case,threads,round,engine,us,user_s,sys_s,minor,major,read_bytes,read_chars,cpu_us,throttled_us"
snap() {
  local -a f
  read -ra f <"/proc/$pid/stat"
  minor=${f[9]}; major=${f[11]}
  while read -r label val; do
    case $label in read_bytes:) disk=$val ;; rchar:) chars=$val ;; esac
  done <"/proc/$pid/io"
  cg=0; throttle=0
  while read -r label val; do
    case $label in usage_usec) cg=$val ;; throttled_usec) throttle=$val ;; esac
  done </sys/fs/cgroup/cpu.stat
}
for spec in ${CASES:-url:1 url:8 raw:8 title:8 taxi:1 taxi:8 Q37:8 Q38:8}; do
  setup "${spec%:*}" "${spec#*:}"
  "$root/table" "${args[@]}" >/tmp/ref
  digest=$(sort /tmp/ref | sha256sum | cut -d' ' -f1)
  case $name in
    *37) [[ $digest == df92e90d7f09138e0d272f4718ab6539e4dd20341a999c9bfe9de0c3e8a07313 ]] ;;
    *38) [[ $digest == b5d8ec05f7bb0312a91da7ac13ba724e2d62595be8c14076d9c6129c18b04b00 ]] ;;
  esac
  echo "$name $threads $digest" >&2
  mode=default
  if [[ $variant == small* ]]; then mode=small; fi
  coproc DB { exec /tmp/pages "$mode" stdbuf -oL -eL "$root/duckdb" -batch -bail -csv -noheader 2>&1; }
  pid=$DB_PID input=${DB[1]} output=${DB[0]}
  printf "SET threads=%s;\n" "$threads" >&"$input"
  if [[ $variant == *ram ]]; then
    printf 'CREATE TABLE hot AS SELECT * FROM read_parquet([%s]);\n' "${paths%,}" >&"$input"
    sql="${sql/read_parquet(*\])/hot}"
    [[ $sql == *"FROM hot"* ]]
  fi
  if [[ -n ${SETTINGS:-} ]]; then printf '%s\n' "$SETTINGS" >&"$input"; fi
  printf "SELECT current_setting('threads');\n.timer on\n" >&"$input"
  read -r -t 120 line <&"$output"
  if [[ $line != "$threads" ]]; then echo "$line" >&2; exit 1; fi
  for ((r=0;r<=${ROUNDS:-5};r++)); do
    order=(duck zero)
    if (((block+r)%2)); then order=(zero duck); fi
    if [[ ${DUCK_ONLY:-0} == 1 ]]; then order=(duck); fi
    for engine in "${order[@]}"; do
      if [[ $engine == duck ]]; then
        snap
        m0=$minor; m1=$major; d0=$disk; c0=$chars; u0=$cg; t0=$throttle
        start=$EPOCHREALTIME
        printf '.once /tmp/actual\n%s\n.print DONE\n' "$sql" >&"$input"
        read -r -t 120 timer <&"$output"
        if [[ $timer != "Run Time"* ]]; then echo "$timer" >&2; exit 2; fi
        read -r -t 120 line <&"$output"
        end=$EPOCHREALTIME
        [[ $line == DONE ]]
        snap
        read -ra tm <<<"$timer"
        counters="${tm[6]},${tm[8]},$((minor-m0)),$((major-m1)),$((disk-d0)),$((chars-c0)),$((cg-u0)),$((throttle-t0))"
      else
        start=$EPOCHREALTIME
        "$root/table" "${args[@]}" >/tmp/actual
        end=$EPOCHREALTIME
        counters=',,,,,,,'
      fi
      cmp /tmp/ref /tmp/actual
      echo "$rt,$variant,$block,$name,$threads,$r,$engine,$((10#${end/./}-10#${start/./})),$counters"
    done
    if ((r==1)); then grep -E '^(THP_enabled|VmRSS|HugetlbPages)' /proc/$pid/status >&2; grep -E '^AnonHugePages' /proc/$pid/smaps_rollup >&2; fi
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
done
