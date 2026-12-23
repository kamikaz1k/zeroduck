#!/bin/bash
set -euo pipefail
cd /bench/parquet-testing/data
export HOME=/tmp LC_ALL=C
echo file,engine,setting,rows,sum,defined
for f in datapage_v1-*compressed-checksum.parquet; do
  plain="SELECT count(*),sum(a),count(a) FROM read_parquet('$f')"
  for mode in unfiltered default filter_pushdown statistics_propagation materialized; do
    case $mode in
      unfiltered) sql="$plain;" ;;
      default) sql="$plain WHERE a IS NOT NULL;" ;;
      materialized) sql="CREATE TEMP TABLE t AS SELECT a FROM read_parquet('$f'); SELECT count(*),sum(a),count(a) FROM t WHERE a IS NOT NULL;" ;;
      *) sql="SET disabled_optimizers='$mode'; $plain WHERE a IS NOT NULL;" ;;
    esac
    rows=$(/bench/duckdb -batch -csv -noheader -nullvalue NULL -c "SET threads=1; $sql")
    echo "$f,duck,$mode,$rows"
  done
  actual=$(/bench/table a nn 0 a "$f")
  echo "$f,zero,nn,$actual"
  [[ $rows == "$actual" ]]
done
