#!/bin/bash
# Check every group, independent of tie order. Keep verification outside timed runs.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/real
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
sql="SELECT '0x'||hex(SearchPhrase),count(*) FROM read_parquet([${files%,}]) WHERE SearchPhrase<>''::BLOB GROUP BY SearchPhrase;"
canonical() { sort -S 32M -T /tmp | tee >(wc -l >&2) | sha256sum; }
expected=$(/bench/duckdb -batch -csv -noheader -c "SET threads=8; $sql" | canonical)
actual=$(/bench/table --by SearchPhrase SearchPhrase ne : '*' '+#' "${paths[@]}" | canonical)
echo "DuckDB $expected"
echo "ZeroLang $actual"
[[ $actual == "$expected" ]]

# Same writer and schema on both sides of the arena capacity.
for rows in 100000 900000; do
  /bench/duckdb -batch -c "SET threads=1; COPY (SELECT repeat('k',1024)||i::VARCHAR AS w FROM range($rows) t(i)) TO '/tmp/$rows.parquet' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 65536);"
  status=0
  timeout 90 /bench/table --by w w ne : '*' '#10' "/tmp/$rows.parquet" >/tmp/top || status=$?
  echo "$rows distinct keys, status $status, $(wc -l </tmp/top) output rows"
  if ((rows == 100000)); then
    [[ $status == 0 && $(wc -l </tmp/top) == 10 ]]
  else
    [[ $status == 2 && ! -s /tmp/top ]]
  fi
done
