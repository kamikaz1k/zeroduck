#!/bin/bash
# Isolate pass count on a fixed, one-pass-sized subset and size a spill stream.
set -euo pipefail
cd /bench/real
export LC_ALL=C HOME=/tmp
sha256sum /bench/length /bench/duckdb >&2
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
query="SELECT '0x'||hex(URL),c FROM (SELECT URL,count(*) AS c FROM read_parquet([${files%,}]) GROUP BY URL ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
duck() { /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2300MB'; SET temp_directory='/tmp/spill'; $1"; }
echo round,method,ms
for r in {0..3}; do
  order=(duck 1 2 4 8 scan)
  if ((r%2)); then order=(scan 8 4 2 1 duck); fi
  for method in "${order[@]}"; do
    start=$EPOCHREALTIME
    case $method in
      duck) duck "$query" >/tmp/out ;;
      scan) /bench/length URL starts_with : '*' '+@' "${paths[@]}" >/tmp/out ;;
      *) measure="*$method"; if [[ $method == 1 ]]; then measure='*'; fi
         /bench/length --by URL URL starts_with : "$measure" '+#10' "${paths[@]}" >/tmp/out ;;
    esac
    end=$EPOCHREALTIME
    if [[ $method == scan ]]; then
      if [[ $r == 0 ]]; then duck "SELECT count(URL) FROM read_parquet([${files%,}]);" >/tmp/count; fi
      cmp /tmp/count /tmp/out
    else
      if [[ $r == 0 && $method == duck ]]; then sort /tmp/out >/tmp/ref; fi
      sort -s -t, -k2,2nr -C /tmp/out
      cmp /tmp/ref <(sort /tmp/out)
    fi
    echo "$r,$method,$(( (10#${end/./}-10#${start/./})/1000 ))"
  done
done
# DuckDB's hash is only a proxy for prospective partition skew.
echo 'partition,rows,payload_bytes,length_prefixed_bytes,aligned_hash_count_bytes' >&2
duck "SELECT hash(URL)%8 AS p,count(*),sum(octet_length(URL)),sum(octet_length(URL)+4),sum(((octet_length(URL)+27)//8)*8) FROM read_parquet('hits/*.parquet') GROUP BY p ORDER BY p;" >&2
