#!/bin/bash
# One end-to-end capacity check. The URL column was verified to have no NULLs.
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /bench/real
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
sha256sum /bench/length /bench/duckdb >&2
echo engine,passes,elapsed_ms
start=$EPOCHREALTIME
/bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2300MB'; SET temp_directory='/tmp/spill'; SET max_temp_directory_size='12GB'; SELECT '0x'||hex(URL),c FROM (SELECT URL,count(*) AS c FROM read_parquet([${files%,}]) GROUP BY URL ORDER BY c DESC LIMIT 10) ORDER BY c DESC;" >/tmp/ref
end=$EPOCHREALTIME
echo "duck,1,$(( (10#${end/./}-10#${start/./})/1000 ))"
start=$EPOCHREALTIME
timeout 480 /bench/length --by URL URL starts_with : "*$PASSES" '+#10' "${paths[@]}" >/tmp/out
end=$EPOCHREALTIME
for file in /tmp/ref /tmp/out; do
  [[ $(wc -l <"$file") == 10 ]]
  sort -s -t, -k2,2nr -C "$file"
done
cmp <(sort /tmp/ref) <(sort /tmp/out)
echo "reader,$PASSES,$(( (10#${end/./}-10#${start/./})/1000 ))"
sha256sum /tmp/ref /tmp/out >&2
cat /sys/fs/cgroup/memory.events >&2
