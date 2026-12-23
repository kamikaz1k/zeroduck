#!/bin/bash
# Same fixture and single-thread query for each candidate in a round.
set -euo pipefail
export LC_ALL=C
TRIALS=${TRIALS:-6}
cd /tmp
cp /bench/duckdb .
for name in "$@"; do cp "/bench/$name" .; done
sha256sum duckdb "$@" >&2
./duckdb -version >&2
echo 'layout,rows,run,engine,start,end,matches,total,defined'
for rows in ${SIZES:-10000000 100000000}; do
  for layout in present id amount both; do
    id='((i*7919)%1000003)-499000'
    amount='((i*73)%2000003)-1000000'
    if [[ $layout == id || $layout == both ]]; then id="if(hash(i,17)%10=0,NULL,$id)"; fi
    if [[ $layout == amount || $layout == both ]]; then amount="if(hash(i,53)%5=0,NULL,$amount)"; fi
    ./duckdb -batch -c "SET threads=1; COPY (SELECT ($id)::BIGINT customer_id, ($amount)::BIGINT amount FROM range($rows) t(i)) TO 'data.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE 122880)"
    echo "$layout rows=$rows bytes=$(stat -c%s data.parquet)" >&2
    ./duckdb -csv -c "SELECT path_in_schema,encodings,sum(stats_null_count) AS nulls FROM parquet_metadata('data.parquet') GROUP BY ALL ORDER BY 1" >&2
    oracle=$(./duckdb -csv -noheader -c "SELECT count(*),sum(amount),count(amount) FROM 'data.parquet' WHERE customer_id>=1000")
    expected=${oracle%,*}
    engines=("$@")
    for ((run=0; run<=${TRIALS:-6}; run++)); do
      for engine in "${engines[@]}"; do
        start=$EPOCHREALTIME
        "./$engine" <data.parquet >result
        end=$EPOCHREALTIME
        actual=$(od -An -t d8 -w24 result | awk '{print $1 "," $2 "," $3}')
        [[ $actual == "$oracle" ]] || { echo "$engine: $actual vs $oracle" >&2; exit 1; }
        echo "$layout,$rows,$run,$engine,$start,$end,$actual"
      done
      engines=("${engines[@]:1}" "${engines[0]}")
    done
    if [[ ${REFERENCE:-1} == 1 ]]; then
      echo "resident $layout $rows" >&2
      {
        echo 'SET threads=1;'
        echo '.timer on'
        for ((r=0; r<=${TRIALS:-6}; r++)); do echo "SELECT count(*),sum(amount) FROM 'data.parquet' WHERE customer_id>=1000;"; done
      } | ./duckdb -batch -csv -noheader >resident 2>&1
      cat resident >&2
      [[ $(grep -Fxc "$expected" resident) == $((TRIALS+1)) ]]
    fi
  done
done
