#!/bin/bash
# Compare all output keys including low-frequency ones in both schedules.
set -euo pipefail
cd /bench/real
export LC_ALL=C HOME=/tmp
sha256sum /bench/{table,v29,duckdb} >&2
echo 'case,groups,rows,old_record_bytes,new_record_bytes,sha256'
check() {
  local name=$1 key=$2 condition=$3
  shift 3
  printf -v files "'%s'," "${paths[@]}"
  /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex($key),count(*) FROM read_parquet([${files%,}]) WHERE $condition GROUP BY $key;" | sort -S 128M >/tmp/oracle
  for mode in '+#' '^#'; do
    /bench/table --by "$key" "$@" '*' "$mode" "${paths[@]}" | sort -S 128M >/tmp/result
    cmp /tmp/oracle /tmp/result
  done
  # Live records only. Excludes page rounding, abandoned reservations and dictionaries.
  awk -F, -v name="$name" '{
    n=(length($1)-2)/2; total+=$2
    before+=8*int((n+71)/8)
    after+=8*int(((n<44?44:n)+27)/8)
  } END {printf "%s,%d,%d,%d,%d,",name,NR,total,before,after}' /tmp/oracle
  sha256sum /tmp/oracle | cut -d' ' -f1
}
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
for col in URL Title; do
  check "$col" "$col" "CounterID=62 AND EventDate>=15887 AND EventDate<15918 AND DontCountHits=0 AND IsRefresh=0 AND $col<>''" \
    --and EventDate ge '15887&lt15918' --and DontCountHits eq 0 --and IsRefresh eq 0 --and "$col" ne : CounterID eq 62
done
for shape in hot spread dict many; do
  paths=(filtered/"$shape"-*.parquet)
  [[ ${#paths[@]} == 8 ]]
  for cutoff in 90 10; do
    check "$shape-$cutoff" k "gate<$cutoff AND k<>''" --and k ne : gate lt "$cutoff"
  done
done
