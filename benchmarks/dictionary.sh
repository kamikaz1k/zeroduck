#!/bin/bash
set -euo pipefail
export LC_ALL=C
CHECK_ONLY=1 bash /scripts/orders.sh
echo 'rows,encoding,run,engine,start,end,matches,total,defined'
for rows in 10000000 100000000; do
  expected=''
  for encoding in plain dictionary; do
    option=''
    if [[ $encoding == plain ]]; then option=', DICTIONARY_SIZE_LIMIT 1'; fi
    ./duckdb -batch -c "SET threads=1; COPY (SELECT ((i*7919)%1000003-499000)::BIGINT customer_id, ((i*73)%20001-10000)::BIGINT amount FROM range($rows) t(i)) TO '$encoding.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE 122880 $option)"
    echo "rows=$rows encoding=$encoding bytes=$(stat -c%s "$encoding.parquet")" >&2
    ./duckdb -csv -c "SELECT path_in_schema,encodings,count(*) AS chunks FROM parquet_metadata('$encoding.parquet') GROUP BY ALL ORDER BY 1,2" >&2
    ndict=$(./duckdb -csv -noheader -c "SELECT count(*) FROM parquet_metadata('$encoding.parquet') WHERE path_in_schema='amount' AND encodings='PLAIN_DICTIONARY'")
    if [[ $encoding == plain ]]; then [[ $ndict == 0 ]]; else [[ $ndict -gt 0 ]]; fi
    oracle=$(./duckdb -csv -noheader -c "SELECT count(*),sum(amount),count(amount) FROM '$encoding.parquet' WHERE customer_id>=1000")
    [[ -z $expected || $oracle == "$expected" ]]
    expected=$oracle
  done
  for run in {0..6}; do
    layouts=(plain dictionary)
    if ((run%2)); then layouts=(dictionary plain); fi
    for encoding in "${layouts[@]}"; do
      start=$EPOCHREALTIME
      ./orders <"$encoding.parquet" >result
      end=$EPOCHREALTIME
      actual=$(od -An -t d8 -w24 result | awk '{print $1 "," $2 "," $3}')
      [[ $actual == "$expected" ]] || { echo "Mismatch $actual vs $expected" >&2; exit 1; }
      echo "$rows,$encoding,$run,orders,$start,$end,$actual"
    done
  done
  for encoding in plain dictionary; do
    echo "resident $rows $encoding" >&2
    {
      echo 'SET threads=1;'
      echo '.timer on'
      for run in {0..6}; do echo "SELECT count(*),sum(amount) FROM '$encoding.parquet' WHERE customer_id>=1000;"; done
    } | ./duckdb -batch -csv -noheader >resident 2>&1
    cat resident >&2
    [[ $(grep -Fxc "${expected%,*}" resident) == 7 ]]
  done
done
