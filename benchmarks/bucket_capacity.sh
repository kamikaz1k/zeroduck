#!/bin/bash
# 50k long values keep the threshold at zero. Candidate allocation must
# exhaust, then all eight regular partitions must fit. No generated code.
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /tmp
/bench/duckdb -batch -bail -c "SET threads=1; SET memory_limit='1200MB'; COPY (
 SELECT repeat('x',19000)||lpad(i::VARCHAR,6,'0') AS w FROM range(50000) t(i)
 UNION ALL SELECT repeat('x',19000)||'000000' FROM range(5)
 ) TO 'long.parquet' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 2048, DICTIONARY_SIZE_LIMIT 1);"
status=0
timeout 120 /bench/table --by w w ne : '*' '#1' long.parquet >/tmp/reject || status=$?
[[ $status == 2 && ! -s /tmp/reject ]]
echo "One pass rejected the input, status 2 and no output" >&2
for reader in table bucket-audit; do
  timeout 180 "/bench/$reader" --by w w ne : '*a' '#1' long.parquet >"/tmp/$reader" 2>/tmp/stats
  awk -F, 'NF!=2 || $2!=6 || length($1)!=38014 || substr($1,38003)!="303030303030"{exit 1}END{if(NR!=1) exit 1}' "/tmp/$reader"
done
cmp /tmp/table /tmp/bucket-audit
echo 'cutoff,proof_retry,capacity_retry,mask,ordinal,reserved_bytes'
od -An -tu8 -w48 -v /tmp/stats | awk 'BEGIN{OFS=","}
  NF!=6 || $1 || $2 {exit 1}
  NR==1 && ($3!=0 || $4!=48 || $5!=0){exit 1}
  NR>1 && ($3!=48 || $4!=7 || $5!=NR-2){exit 1}
  {print $1,$2,$3,$4,$5,$6-132*1024*1024}
  END{if(NR!=9) exit 1}'
