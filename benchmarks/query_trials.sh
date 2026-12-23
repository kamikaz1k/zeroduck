#!/bin/bash
# Native ARM64, file creation and Docker startup outside timings.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /tmp
/bench/duckdb -version >&2
sha256sum /bench/query /bench/duckdb >&2
echo rows,codec,run,engine,start,end,matches,sum,defined
for rows in 10000000 100000000; do
  prior=''
  for codec in uncompressed snappy; do
    /bench/duckdb -batch -c "SET threads=1; COPY (
      SELECT if(hash(i,53)%5=0,NULL,(i*73)%2000003-1000000)::BIGINT revenue,
             i::BIGINT unused,
             if(hash(i,17)%10=0,NULL,(i*7919)%1000003-499000)::INTEGER buyer
      FROM range($rows) t(i)) TO 'wide.parquet' (FORMAT PARQUET, ROW_GROUP_SIZE 122880, COMPRESSION $codec)"
    echo "$rows $codec bytes=$(stat -c%s wide.parquet)" >&2
    /bench/duckdb -csv -c "SELECT path_in_schema,compression,encodings,sum(stats_null_count) nulls_count FROM parquet_metadata('wide.parquet') GROUP BY ALL ORDER BY 1" >&2
    sql="SELECT count(*),sum(revenue),count(revenue) FROM 'wide.parquet' WHERE buyer>=1000"
    expected=$(/bench/duckdb -csv -noheader -c "$sql")
    [[ -z $prior || $expected == "$prior" ]]
    prior=$expected
    for run in {0..6}; do
      engines=(zero duckdb)
      if ((run%2)); then engines=(duckdb zero); fi
      for engine in "${engines[@]}"; do
        start=$EPOCHREALTIME
        if [[ $engine == zero ]]; then
          /bench/query buyer ge 1000 revenue <wide.parquet >result
        else
          /bench/duckdb -csv -noheader -c "SET threads=1; $sql" >result
        fi
        end=$EPOCHREALTIME
        actual=$(cat result)
        [[ $actual == "$expected" ]] || { echo "Mismatch $actual vs $expected" >&2; exit 1; }
        echo "$rows,$codec,$run,$engine,$start,$end,$actual"
      done
    done
    for threads in 1 default; do
      echo "resident $rows $codec $threads" >&2
      {
        if [[ $threads == 1 ]]; then echo 'SET threads=1;'; fi
        echo "SELECT current_setting('threads');"
        echo '.timer on'
        for run in {0..6}; do echo "$sql;"; done
      } | /bench/duckdb -batch -csv -noheader >resident 2>&1
      cat resident >&2
      [[ $(grep -Fxc "$expected" resident) == 7 ]]
    done
  done
done
