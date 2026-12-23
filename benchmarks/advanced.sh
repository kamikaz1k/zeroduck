#!/bin/bash
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /tmp
db=/bench/duckdb
bin=/bench/advanced
$db -version >&2
sha256sum "$bin" >&2
echo rows,layout,query,round,start,end
for n in 1000000 10000000 100000000; do
 for layout in scatter cluster; do
  # Same number of nulls in both columns. Shift positions to avoid overlap bias.
  a='i%10=0'
  b='i%10=4'
  if [[ $layout == cluster ]]; then a='i%100000<10000'; b='(i+35000)%100000<10000'; fi
  {
    echo 'SET threads=1;'
    for j in {0..7}; do
      echo "COPY (SELECT if($a,NULL,((i*7919+i//10)%100)::INTEGER) k,
      if($b,NULL,(i*73)%2000003-1000000)::BIGINT v FROM range($((j*n/8)),$(((j+1)*n/8))) t(i))
      TO '$j.parquet' (FORMAT PARQUET, ROW_GROUP_SIZE 122880, COMPRESSION SNAPPY);"
    done
  } | "$db" -batch
  "$db" -csv -c "SELECT DISTINCT path_in_schema,encodings FROM parquet_metadata('*.parquet')" >&2
  for q in 0 1 10 50 100 group; do
    args=(k lt "$q" v)
    sql="SELECT count(*),sum(v),count(v) FROM '*.parquet' WHERE k<$q"
    if [[ $q == group ]]; then
      args=(k lt 50 v '#')
      sql="SELECT k,count(*),sum(v),count(v),min(v),max(v),sum(v)::varchar||'/'||count(v)::varchar FROM '*.parquet' WHERE k<50 GROUP BY k ORDER BY k"
    fi
    "$db" -csv -noheader -c "$sql" >expected
    echo "case $n $layout $q $(head -1 expected)" >&2
    for r in {0..3}; do
      start=$EPOCHREALTIME
      "$bin" "${args[@]}" *.parquet >actual
      end=$EPOCHREALTIME
      cmp expected actual
      echo "$n,$layout,$q,$r,$start,$end"
    done
    for threads in 1 default; do
      echo "resident $n $layout $q $threads" >&2
      {
        if [[ $threads == 1 ]]; then echo 'SET threads=1;'; fi
        echo "SELECT current_setting('threads');"
        echo '.timer on'
        for r in {0..3}; do echo "$sql;"; done
      } | "$db" -batch -csv -noheader >resident 2>&1
      head -1 resident >&2
      grep '^Run Time' resident >&2
      grep -v '^Run Time' resident | tail -n +2 >answers
      cat expected expected expected expected | cmp - answers
    done
  done
 done
done
