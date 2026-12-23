#!/bin/bash
# Only source this for diagnostic sweeps. Save both snapshots because
# kernel counter updates can lag, and not all guests expose pressure.
declare -a pressure_fields=(user_usec system_usec pgfault pgmajfault pgscan pgsteal
  pgscan_direct pgsteal_direct pgscan_kswapd pgsteal_kswapd workingset_refault_file
  workingset_activate_file anon file kernel pagetables shmem file_mapped
  cpu_some memory_some memory_full io_some io_full)
echo "pressure,case,round,position,engine,point,duck_rss,$(IFS=,;echo "${pressure_fields[*]}")" >&2
pressure_sample() {
  local point=$1 key value rest resource typ field stats rss=0 tail=
  local -A sample_values=()
  for stats in cpu.stat memory.stat; do
    while read -r key value rest; do
      [[ $value =~ ^[0-9]+$ ]] && sample_values[$key]=$value
    done <"/sys/fs/cgroup/$stats"
  done
  for resource in cpu memory io; do
    if [[ -r /sys/fs/cgroup/$resource.pressure ]]; then
      while read -r typ rest; do
        value=${rest##*total=}
        [[ $value =~ ^[0-9]+$ ]] && sample_values[${resource}_$typ]=$value
      done <"/sys/fs/cgroup/$resource.pressure"
    fi
  done
  while read -r key value rest; do
    if [[ $key == VmRSS: ]]; then rss=$((1024*value)); fi
  done <"/proc/$pid/status"
  for field in "${pressure_fields[@]}"; do tail+=",${sample_values[$field]:-}"; done
  echo "pressure,$item,$pass,$seat,$engine,$point,$rss$tail" >&2
}
