#!/bin/bash
# Fresh CLI processes on both sides. No cost for persistent sessions or staging.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/real
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
reader=/bench/${READER:-table}
sha256sum "$reader" /bench/duckdb >&2
/bench/duckdb --version >&2
echo round,method,ms,peak_cgroup_bytes
for ((r=0;r<=${ROUNDS:-3};r++)); do
  order=(duck adaptive)
  if ((r%2)); then order=(adaptive duck); fi
  for method in "${order[@]}"; do
    start=$EPOCHREALTIME
    if [[ $method == duck ]]; then
      timeout 300 /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='${DUCK_MB:-2300}MB'; SET temp_directory='/tmp/spill'; SET max_temp_directory_size='12GB'; SELECT '0x'||hex(URL),c FROM (SELECT URL,count(*) AS c FROM read_parquet([${files%,}]) GROUP BY URL ORDER BY c DESC LIMIT 10) ORDER BY c DESC;" >/tmp/out
    else
      timeout 300 "$reader" --by URL URL starts_with : '*a' '+#10' "${paths[@]}" >/tmp/out
    fi
    end=$EPOCHREALTIME
    [[ $(wc -l </tmp/out) == 10 ]]
    sort -s -t, -k2,2nr -C /tmp/out
    if [[ $r == 0 && $method == duck ]]; then sort /tmp/out >/tmp/ref; fi
    cmp /tmp/ref <(sort /tmp/out)
    sha256sum /tmp/out >&2
    echo "$r,$method,$(( (10#${end/./}-10#${start/./})/1000 )),$(< /sys/fs/cgroup/memory.peak)"
  done
done
cat /sys/fs/cgroup/memory.events >&2
