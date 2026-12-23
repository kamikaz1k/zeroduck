#!/bin/bash
set -euo pipefail
export LC_ALL=C
[[ $(uname -m) == aarch64 ]]
cp /bench/{scan,duckdb} .
./duckdb -version >&2
sha256sum scan duckdb >&2
sql="SET threads=1; SELECT count(*),sum(n) FROM read_parquet('data.parquet') WHERE n>=0"
echo rows,run,engine,start,end,matches,total
for groups in 82 819; do
  rows=$((122880*groups))
  case ${LAYOUT:-mixed} in
    mixed) expr="(i*7919)%1000003-500000" ;;
    sorted) expr="i-$((rows*9/10))" ;;
    *) exit 2 ;;
  esac
  ./duckdb -batch -c "SET threads=1; COPY (SELECT ($expr)::BIGINT AS n FROM range($rows) t(i)) TO 'data.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE 122880)"
  expected=$(./duckdb -csv -noheader -c "$sql")
  for run in {0..9}; do
    engines=(zero duckdb)
    if ((run%2)); then engines=(duckdb zero); fi
    for engine in "${engines[@]}"; do
      if [[ $engine == zero ]]; then
        start=$EPOCHREALTIME
        ./scan <data.parquet >result
        end=$EPOCHREALTIME
        actual=$(od -An -t d8 result | awk '{print $1 "," $2}')
      else
        start=$EPOCHREALTIME
        ./duckdb -csv -noheader -c "$sql" >result
        end=$EPOCHREALTIME
        actual=$(cat result)
      fi
      [[ $actual == "$expected" ]] || { echo "Mismatch $actual vs $expected" >&2; exit 1; }
      echo "$rows,$run,$engine,$start,$end,$actual"
    done
  done

  # Measure DuckDB without process startup, including default parallelism.
  for threads in 1 default; do
    echo "resident rows=$rows threads=$threads" >&2
    {
      if [[ $threads == 1 ]]; then echo 'SET threads=1;'; fi
      echo "SELECT current_setting('threads');"
      echo '.timer on'
      for run in {0..9}; do echo "${sql#*;};"; done
    } | ./duckdb -batch -csv -noheader >resident 2>&1
    cat resident >&2
    [[ $(grep -Fxc "$expected" resident) == 10 ]]
  done
done
bash /scripts/check.sh
