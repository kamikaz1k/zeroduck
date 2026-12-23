#!/bin/bash
# Runs inside the benchmark sandbox. Nonuniform winners have known distinct
# cardinalities. Every key includes 1 KiB of text before the numeric suffix.
set -euo pipefail
export HOME=/tmp
p=/tmp/long.parquet
/bench/duckdb -batch -c "SET threads=1; COPY (
SELECT repeat('k',1024)||i::VARCHAR AS w, 0::BIGINT AS u FROM range(900000) t(i)
UNION ALL SELECT repeat('k',1024)||i::VARCHAR AS w, j AS u FROM range(10) t(i),range(1,11) s(j) WHERE j<=i+1
) TO '$p' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 65536);"
status=0
timeout 120 /bench/table --by w w ne : u '#d10' "$p" >/tmp/out || status=$?
echo "Single pass exited $status and produced $(wc -c </tmp/out) bytes"
[[ $status == 2 && ! -s /tmp/out ]]
for mode in '#d2:10' '+#d2:10' '^#d2:10'; do
  timeout 120 /bench/table --by w w ne : u "$mode" "$p" >/tmp/winners
  awk -F, 'NF!=2 || $2!=12-NR || length($1)!=2052 || substr($1,2051)!=30+10-NR {exit 1} END {if (NR!=10) exit 1}' /tmp/winners
  echo "$mode returned all ten winners in order, counts 11 down to 2"
done
