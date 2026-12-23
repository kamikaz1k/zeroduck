#!/bin/bash
set -euo pipefail
cd /bench/real
export HOME=/tmp LC_ALL=C
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
sql="SET threads=8; SET memory_limit='1500MB'; SET temp_directory='/tmp/spill'; SELECT '0x'||hex(SearchPhrase),c FROM (SELECT SearchPhrase,count(DISTINCT UserID) c FROM read_parquet([${files%,}],binary_as_string=true) WHERE SearchPhrase<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
args=(--by SearchPhrase SearchPhrase ne : UserID '+#d10' "${paths[@]}")
sha256sum /bench/v26 /bench/profile26 /bench/duckdb >&2
echo engine,round,elapsed_ms,minor_and_major_faults,major_faults,refault_file,memstall_us,peak_bytes
snapshot() {
  read -r faults major refault < <(awk '/^pgfault /{a=$2} /^pgmajfault /{b=$2} /^workingset_refault_file /{c=$2} END{print a,b,c}' /sys/fs/cgroup/memory.stat)
  stall=$(awk '/^some / {split($5,t,"="); print t[2]}' /sys/fs/cgroup/memory.pressure)
}
for round in {0..5}; do
  order=(duck v26)
  if ((round%2)); then order=(v26 duck); fi
  for engine in "${order[@]}"; do
    cmd=(/bench/v26 "${args[@]}")
    if [[ $engine == duck ]]; then cmd=(/bench/duckdb -batch -csv -noheader -c "$sql"); fi
    snapshot
    f=$faults m=$major a=$refault s=$stall
    start=$EPOCHREALTIME
    "${cmd[@]}" >/tmp/out
    end=$EPOCHREALTIME
    snapshot
    echo "$engine,$round,$(( (10#${end/./}-10#${start/./})/1000 )),$((faults-f)),$((major-m)),$((refault-a)),$((stall-s)),$(< /sys/fs/cgroup/memory.peak)"
    sort -s -t, -k2,2nr -C /tmp/out
    [[ $(wc -l </tmp/out) == 10 ]]
    if [[ $round == 0 && $engine == duck ]]; then sort /tmp/out >/tmp/oracle; fi
    cmp /tmp/oracle <(sort /tmp/out)
  done
done
for trial in 1 2; do
  /bench/profile26 "${args[@]}" >/tmp/out 2>/tmp/pc
  cmp /tmp/oracle <(sort /tmp/out)
  od -An -tu8 -w8 -v /tmp/pc | sort -n | uniq -c >&2
done
cat /sys/fs/cgroup/memory.events >&2
