#!/bin/bash
set -eu
grep -E '^Cpus_allowed_list|^Mems_allowed_list' /proc/self/status
for item in /sys/fs/cgroup/{cpu.max,cpuset.cpus.effective} /proc/sys/kernel/perf_event_paranoid; do
  if [[ -r $item ]]; then echo "$item $(cat "$item")"; fi
done
for cpu in /sys/devices/system/cpu/cpu[0-9]*; do
  for entry in "$cpu"/cache/index*; do
    [[ -d $entry ]] || continue
    echo "${cpu##*/} L$(cat "$entry/level") $(cat "$entry/type") $(cat "$entry/size" 2>/dev/null || echo unknown) line=$(cat "$entry/coherency_line_size" 2>/dev/null || echo unknown) shared=$(cat "$entry/shared_cpu_list")"
  done
done
command -v taskset || true
