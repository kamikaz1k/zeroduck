#!/bin/bash
set -euo pipefail
# Run inside the benchmark container after the timed scans.
reject() {
  if ./scan <"$1" >result; then echo "unexpected success: $1" >&2; exit 1
  else [[ $? == 2 && ! -s result ]]; fi
}
reject /dev/null
head -c 128 data.parquet >broken
reject broken
head -c 1000000 data.parquet >broken
reject broken
./duckdb -batch -c "COPY (SELECT i::BIGINT n FROM range(122880) t(i)) TO 'single.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED)"
./scan <single.parquet >result
[[ $(od -An -t d8 result | awk '{print $1 "," $2}') == 122880,7549685760 ]]
for pos in 0 4 34 $(($(stat -c%s single.parquet)-1)); do
  cp single.parquet broken
  printf '\377' | dd of=broken bs=1 seek="$pos" conv=notrunc status=none
  reject broken
done
echo 'Standalone scan checks passed' >&2

# Validate a variety of V1 page sizes and both forms of definition levels.
compare() {
  ./duckdb -batch -c "SET threads=1; COPY (SELECT ($2)::BIGINT AS measure FROM range($1) t(i)) TO 'case.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE $3)"
  expected=$(./duckdb -csv -noheader -c "SELECT count(*),coalesce(sum(measure),0) FROM 'case.parquet' WHERE measure>=0")
  ./scan <case.parquet >result || { echo "rejected: $*" >&2; exit 1; }
  actual=$(od -An -t d8 result | awk '{print $1 "," $2}')
  [[ $actual == "$expected" ]] || { echo "$* $actual != $expected" >&2; exit 1; }
}
for rows in 0 1 7 63 64 255 256 257 2049 8192 65537 122881 300001; do
  compare "$rows" 'i-7' 16384
done
compare 1000 NULL 2048
compare 1000 'if(i<500,NULL,i)' 2048
compare 1000 'if(i%79=0,NULL,i)' 2048
compare 7 'if(i%3=0,NULL,i)' 2048
compare 100003 'if(i%3=0,NULL,i-37555)' 8192
compare 20001 'if(i%2=0,NULL,-i)' 4096
compare 250000 'if(i%1024<510,NULL,i-90000)' 32768
compare 1000001 'i-500000' 1001472
echo 'Dynamic page and null checks passed' >&2

# Known single-page fixture. Make one change per case.
size=$(stat -c%s single.parquet)
footer=$((size-8-$(od -An -tu4 -j "$((size-8))" -N4 single.parquet)))
for pos in 7 11 16 19 27 31 "$((footer+25))" "$((footer+34))"; do
  cp single.parquet broken
  printf '\377' | dd of=broken bs=1 seek="$pos" conv=notrunc status=none
  reject broken
done
cp single.parquet broken
printf '\200\200\200\200\200\200\200\200' | dd of=broken bs=1 seek=7 conv=notrunc status=none
reject broken
for fields in 'i::INTEGER n' 'i n,i m' 'i::DOUBLE n' '9223372036854775807::BIGINT-i n'; do
  ./duckdb -batch -c "COPY (SELECT $fields FROM range(100) t(i)) TO 'bad.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED)"
  reject bad.parquet
done
./duckdb -batch -c "COPY (SELECT i n FROM range(100) t(i)) TO 'bad.parquet' (FORMAT PARQUET, COMPRESSION SNAPPY)"
reject bad.parquet
echo 'Malformed metadata, unsupported layouts and overflow checks passed' >&2

# The fixed DuckDB 2.0.1 fixture has a one-byte column name and one group.
# Corrupt only metadata. All original page bytes still form a valid scan.
for field in 39 46 53 55 57 61 65 69 128 132 136 138; do
  cp single.parquet broken
  printf '\002' | dd of=broken bs=1 seek="$((footer+field))" conv=notrunc status=none
  reject broken
done
cp single.parquet broken
printf '\004' | dd of=broken bs=1 seek="$((footer+123))" conv=notrunc status=none
reject broken
# Relocate the page by eight bytes. Only the footer offsets identify its start.
{ head -c 4 single.parquet; printf 'padding!'; tail -c +5 single.parquet; } >relocated.parquet
for pos in 69 136; do
  printf '\030' | dd of=relocated.parquet bs=1 seek="$((footer+8+pos))" conv=notrunc status=none
done
./scan <relocated.parquet >result
actual=$(od -An -t d8 result | awk '{print $1 "," $2}')
expected=$(./duckdb -csv -noheader -c "SELECT count(*), sum(n) FROM 'relocated.parquet' WHERE n>=0")
[[ $actual == "$expected" ]]
echo 'Footer mutations and relocated chunk passed' >&2

# Boundary zero qualifies. Poison only the negative group's page to verify
# the scanner can answer from the other group without decoding that page.
./duckdb -batch -c "SET threads=1; COPY (SELECT i-4095 AS n FROM range(4096) t(i)) TO 'sorted.parquet' (FORMAT PARQUET, COMPRESSION UNCOMPRESSED, ROW_GROUP_SIZE 2048)"
second=$(./duckdb -csv -noheader -c "SELECT data_page_offset FROM parquet_metadata('sorted.parquet') WHERE row_group_id=1")
[[ $second -gt 4 ]]
printf '\377' | dd of=sorted.parquet bs=1 seek=4 conv=notrunc status=none
./scan <sorted.parquet >result
[[ $(od -An -t d8 result | awk '{print $1 "," $2}') == 1,0 ]]
printf '\377' | dd of=sorted.parquet bs=1 seek="$second" conv=notrunc status=none
reject sorted.parquet
echo 'Negative-only pruning and zero boundary passed' >&2
