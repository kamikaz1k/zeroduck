#!/bin/bash
# Check the optional second pass on all original shards against fresh DuckDB answers.
set -euo pipefail
cd /bench/real
export LC_ALL=C HOME=/tmp
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
sha256sum /bench/table /bench/duckdb
/bench/duckdb --version
for col in UserID SearchPhrase; do
  predicate=(nn 0)
  if [[ $col == SearchPhrase ]]; then predicate=(starts_with :); fi
  expected=$(/bench/duckdb -batch -csv -noheader -c "SET threads=8; SELECT count(DISTINCT $col) FROM read_parquet('hits/*.parquet');")
  actual=$(/bench/table "$col" "${predicate[@]}" '%2' +@ "${paths[@]}")
  [[ $actual == "$expected" ]]
  echo "$col two-pass result $actual matched DuckDB"
done
/bench/duckdb -batch -csv -noheader -c "SET threads=8; SELECT '0x'||hex(SearchPhrase),count(*) AS c FROM read_parquet('hits/*.parquet') WHERE SearchPhrase<>''::BLOB GROUP BY SearchPhrase ORDER BY c DESC LIMIT 10" >/tmp/oracle
/bench/table --by SearchPhrase SearchPhrase ne : '*2' '+#10' "${paths[@]}" >/tmp/actual
[[ $(wc -l </tmp/actual) == 10 ]]
sort -t, -k2,2nr -s -C /tmp/actual
cmp <(sort /tmp/oracle) <(sort /tmp/actual)
echo 'Two-pass Q13 matched all ten keys and counts in descending frequency order'
