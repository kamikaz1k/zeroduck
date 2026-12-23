#!/bin/bash
set -euo pipefail
export LC_ALL=C
cp /bench/{orders,duckdb} .
./duckdb -version >&2
sha256sum orders duckdb >&2
query="SELECT count(*),coalesce(sum(amount),0),count(amount) FROM 'orders.parquet' WHERE customer_id>=1000"
write_file() {
  ./duckdb -batch -c "SET threads=1; COPY (SELECT ($2)::BIGINT customer_id, ($3)::BIGINT amount FROM range($1) t(i)) TO 'orders.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE $4, DATA_PAGE_SIZE_LIMIT ${5:-104857600})"
}
read_pair() {
  od -An -t d8 -w24 result | awk '{print $1 "," $2 "," $3}'
}
check() {
  write_file "$@"
  ./orders <orders.parquet >result || { echo "Rejected $*" >&2; exit 1; }
  actual=$(read_pair)
  expected=$(./duckdb -csv -noheader -c "$query")
  [[ $actual == "$expected" ]] || { echo "Mismatch $* $actual vs $expected" >&2; exit 1; }
  echo "passed $1 rows: $actual" >&2
}
check 0 i i 2048
for n in 1 7 8 9 15 16 17 255 256 257 2047 2049; do
  check "$n" "if(i%5=0,NULL,999+i)" "if(i%3=1,NULL,-i)" 2048
done
check 4097 "if(i%3=0,NULL,1000+i)" "if(i%7=0,NULL,2*i)" 2048
check 8193 "if(i%2=0,NULL,999+i)" "if(i%2=1,NULL,i)" 2048
# Mix runs, packed tails, and independent nulls in both columns.
for seed in 11 29 53 101; do
  check "$((50000+seed))" "if(hash(i,$seed)%7=0,NULL,hash(i,3)%2000)" "if(hash(i,$seed+1)%3=0,NULL,(i*1717)%99991-50000)" 8192 16384
done
check 3 '999+i' 'i-2' 2048
check 2001 '1000+i' NULL 2048
check 5000 NULL i 2048
check 10003 'if(i%3=0,NULL,i)' 'if(i%7=0,NULL,i-2000)' 2048
check 200000 'if(i%500<301,NULL,i)' 'if(i%61=0,NULL,50000-i)' 8192
check 100003 'if(i%11=0,NULL,i)' 'if(i%2=0,NULL,i-1234)' 122880 65536
pages=$(./duckdb -csv -noheader -c "SELECT count(DISTINCT encoding_stats[1].count) FROM parquet_metadata('orders.parquet')")
[[ $pages == 2 ]]
./duckdb -csv -c "SELECT path_in_schema,row_group_id,num_values,encoding_stats FROM parquet_metadata('orders.parquet')" >&2
check 2500001 'if(i%11=0,NULL,i)' 'if(i%2=0,NULL,1000-i)' 2500608
./duckdb -csv -c "SELECT path_in_schema,row_group_id,num_values,encoding_stats FROM parquet_metadata('orders.parquet')" >&2
reject() {
  if ./orders <orders.parquet >result; then exit 1
  else [[ $? == 2 && ! -s result ]]; fi
}
# Exercise checked addition on the nullable loop too.
write_file 3 '1000+i' 'if(i=1,NULL,9223372036854775807-i)' 2048
reject
write_file 3 '1000+i' 'if(i=1,NULL,-9223372036854775807+i)' 2048
reject
write_file 2 '1000+i' '9223372036854775807-i' 2048
reject
./duckdb -batch -c "COPY (SELECT i amount,i customer_id FROM range(100) t(i)) TO 'orders.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED)"
reject
echo 'Overflow and reversed columns rejected' >&2
check 122880 i '((i*73)%20001)-10000' 122880
./duckdb -csv -c "SELECT path_in_schema,encodings FROM parquet_metadata('orders.parquet')" >&2
# Independently encoded columns, new dictionary per group, then PLAIN fallback.
check 122881 'i%7+997' 'i%5+100*(i//2048)' 2048
check 4096 i 'if(i<2048,i%5,i)' 2048
./duckdb -csv -c "SELECT row_group_id,encodings FROM parquet_metadata('orders.parquet') WHERE path_in_schema='amount'" >&2
check 122880 'if(i%7=0,NULL,i%101+970)' 'if(i%9=0,NULL,i%23-10)' 122880 16384
check 4096 'i//512+996' 'i%1' 4096
check 122880 'i' 'if(i<100000,i%5,i)' 122880
check 2048 'i%3+999' 'i%5' 2048
# Fixed 2.0.1 fixture has a three-entry dictionary. 3 is an invalid ID.
cp orders.parquet original
for mutation in 12:8 68:0 68:1 68:25 69:0 69:127 70:39; do
  cp original orders.parquet
  printf '%b' "$(printf '\\%03o' "${mutation#*:}")" | dd of=orders.parquet bs=1 seek="${mutation%:*}" conv=notrunc status=none
  reject
done
echo 'Dictionary size, width, run bounds and out-of-range ID checks passed' >&2
if [[ ${CHECK_ONLY:-0} == 1 ]]; then exit 0; fi
query="SELECT count(*),sum(amount) FROM 'orders.parquet' WHERE customer_id>=1000"
customer='((i*7919)%1000003)-499000'
amount='((i*73)%2000003)-1000000'
if [[ $LAYOUT == orders_nullable ]]; then
  customer="if(hash(i,17)%10=0,NULL,$customer)"
  amount="if(hash(i,53)%5=0,NULL,$amount)"
fi
echo "layout=$LAYOUT" >&2
echo rows,run,engine,start,end,matches,total
for rows in 10000000 100000000; do
  write_file "$rows" "$customer" "$amount" 122880
  echo "rows=$rows bytes=$(stat -c%s orders.parquet)" >&2
  ./duckdb -csv -c "SELECT path_in_schema,encodings,sum(stats_null_count) AS nulls FROM parquet_metadata('orders.parquet') GROUP BY ALL ORDER BY 1" >&2
  oracle=$(./duckdb -csv -noheader -c "SELECT count(*),sum(amount),count(amount) FROM 'orders.parquet' WHERE customer_id>=1000")
  expected=${oracle%,*}
  echo "matches,sum,defined=$oracle" >&2
  if [[ $LAYOUT == orders_nullable ]]; then
    [[ ${oracle##*,} -gt 0 && ${oracle##*,} -lt ${oracle%%,*} ]]
  else
    [[ ${oracle##*,} == ${oracle%%,*} ]]
  fi
  for run in {0..9}; do
    engines=(zero duckdb)
    if ((run%2)); then engines=(duckdb zero); fi
    for engine in "${engines[@]}"; do
      if [[ $engine == zero ]]; then
        start=$EPOCHREALTIME
        ./orders <orders.parquet >result
        end=$EPOCHREALTIME
        triple=$(read_pair)
        actual=${triple%,*}
        [[ $triple == "$oracle" ]] || { echo "Mismatch $triple vs $oracle" >&2; exit 1; }
      else
        start=$EPOCHREALTIME
        ./duckdb -csv -noheader -c "SET threads=1; $query" >result
        end=$EPOCHREALTIME
        actual=$(cat result)
      fi
      [[ $actual == "$expected" ]] || { echo "Mismatch $actual vs $expected" >&2; exit 1; }
      echo "$rows,$run,$engine,$start,$end,$actual"
    done
  done
  for threads in 1 default; do
    echo "resident rows=$rows threads=$threads" >&2
    {
      if [[ $threads == 1 ]]; then echo 'SET threads=1;'; fi
      echo "SELECT current_setting('threads');"
      echo '.timer on'
      for run in {0..9}; do echo "$query;"; done
    } | ./duckdb -batch -csv -noheader >resident 2>&1
    cat resident >&2
    [[ $(grep -Fxc "$expected" resident) == 10 ]]
  done
done
