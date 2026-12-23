#!/bin/bash
# Run only in the scratch volume container. Check capacity before rescanning.
set -euo pipefail
cd /bench/real
export LC_ALL=C HOME=/tmp
echo 'shards,groups,hottest,minimum_record_bytes,minimum_passes,duck_ms'
for scale in 8 100; do
  paths=(hits/[0-7].parquet)
  if ((scale==100)); then paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet); fi
  [[ ${#paths[@]} == "$scale" ]]
  printf -v files "'%s'," "${paths[@]}"
  start=$EPOCHREALTIME
  /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2300MB'; SET temp_directory='/tmp/spill'; SET max_temp_directory_size='12GB'; SELECT count(*),max(n),sum(((octet_length(URL)+71)//8)*8),count(*)-count(URL) FROM (SELECT URL,count(*) AS n FROM read_parquet([${files%,}]) GROUP BY URL);" >/tmp/size
  end=$EPOCHREALTIME
  IFS=, read -r groups hottest bytes nulls </tmp/size
  [[ $nulls == 0 ]]
  capacity=$((892*1024*1024))
  echo "$scale,$groups,$hottest,$bytes,$(((bytes+capacity-1)/capacity)),$(( (10#${end/./}-10#${start/./})/1000 ))"
done
