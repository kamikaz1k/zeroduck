#!/bin/bash
# Unique long strings exceed one byte arena. Each pass must rediscover the same file.
set -euo pipefail
export HOME=/tmp
p=/tmp/long.parquet
/bench/duckdb -batch -c "SET threads=1; COPY (SELECT repeat('k',1024)||i::VARCHAR AS w FROM range(900000) t(i)) TO '$p' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 65536);"
status=0
timeout 100 /bench/table w starts_with : % @ "$p" >/tmp/out || status=$?
echo "One pass: status $status, $(wc -c </tmp/out) bytes"
[[ $status == 2 && ! -s /tmp/out ]]
for mode in @ +@ ^@; do
  actual=$(timeout 120 /bench/table w starts_with : %2 "$mode" "$p")
  echo "Two passes: $mode $actual"
  [[ $actual == 900000 ]]
done
# All frequencies are one. Check the ten selected values independent of tie order.
timeout 120 /bench/table --by w w ne : '*2' '+#10' "$p" >/tmp/winners
[[ $(wc -l </tmp/winners) == 10 && $(sort -u /tmp/winners | wc -l) == 10 ]]
awk -F, '$2!=1 || length($1)<2052 {exit 1}' /tmp/winners
echo "Two-pass frequency: ten unique long keys with exact counts"
