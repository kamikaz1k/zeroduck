#!/bin/bash
# Run with an anonymous Docker volume at /tmp. Only DuckDB writes spill files.
set -euo pipefail
cd /bench/real
export HOME=/tmp LC_ALL=C
files=(hits/[0-7].parquet)
printf -v paths "'%s'," "${files[@]}"
sql="SELECT '0x'||hex(SearchPhrase),c FROM (SELECT SearchPhrase,count(DISTINCT UserID) c FROM read_parquet([${paths%,}],binary_as_string=true) WHERE SearchPhrase<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
/bench/table --by SearchPhrase SearchPhrase ne : UserID '+#d2:10' "${files[@]}" >/tmp/reference
[[ $(wc -l </tmp/reference) == 10 ]]
echo 'limit_mb,run,latency_seconds,buffer_bytes,peak_temp_bytes,total_bytes_spilled'
for r in {0..4}; do
  limits=(768 160)
  if ((r%2)); then limits=(160 768); fi
  for limit in "${limits[@]}"; do
    /bench/duckdb -batch -csv -noheader -c "SET threads=8; SET memory_limit='${limit}MB'; SET temp_directory='/tmp/spill'; SET max_temp_directory_size='2GB'; SET enable_profiling='json'; SET profiling_output='/tmp/profile.json'; $sql" >/tmp/result
    sort -t, -k2,2nr -s -C /tmp/result
    cmp <(sort /tmp/result) <(sort /tmp/reference)
    /bench/duckdb -batch -csv -noheader -c "SELECT $limit,$r,query.total_time,system.peak_buffer_memory,system.peak_temp_dir_size,system.total_bytes_spilled FROM read_json_auto('/tmp/profile.json', maximum_depth=2);"
  done
done
