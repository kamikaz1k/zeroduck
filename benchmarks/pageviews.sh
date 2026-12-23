#!/bin/bash
# Keep the real source encoding. Compute the full DuckDB answers and
# compare the two-column subset the current reader can actually execute.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/real
sha256sum /bench/table /bench/duckdb >&2
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
src="read_parquet([${files%,}])"
duck() { /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2300MB'; SET temp_directory='/tmp/spill'; $1"; }
# In these files EventDate is UINT16 days since 1970-01-01, not DATE.
base="CounterID=62 AND EventDate>=15887 AND EventDate<15918"
flags="($base) AND DontCountHits=0 AND IsRefresh=0"
echo 'rows,min_day,max_day,days,matched_counter,matched_july,matched_flags,url_rows,title_rows,url_groups,title_groups' >&2
duck "SELECT count(*),min(EventDate),max(EventDate),count(distinct EventDate),count(*) FILTER(CounterID=62),count(*) FILTER($base),count(*) FILTER($flags),count(*) FILTER($flags AND URL<>''),count(*) FILTER($flags AND Title<>''),count(distinct URL) FILTER($flags AND URL<>''),count(distinct Title) FILTER($flags AND Title<>'') FROM $src;" >&2
echo 'shape,round,method,ms'
for shape in july day Q37 Q38; do
  case $shape in
    july) condition="$base"; cutoff='15887&lt15918' ;;
    day) condition='CounterID=62 AND EventDate>=15900 AND EventDate<15901'; cutoff='15900&lt15901' ;;
    Q37) col=URL ;;
    Q38) col=Title ;;
  esac
  if [[ $shape == Q* ]]; then
    sql="SELECT '0x'||hex($col),n FROM (SELECT $col,count(*) AS n FROM $src WHERE $flags AND $col<>'' GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
  else
    sql="SELECT count(*) FROM $src WHERE $condition;"
  fi
  echo "$shape $sql" >&2
  for r in {0..3}; do
    order=(duck reader)
    if ((r%2)); then order=(reader duck); fi
    if [[ $shape == Q* ]]; then order=(duck); fi
    for method in "${order[@]}"; do
      start=$EPOCHREALTIME
      if [[ $method == duck ]]; then duck "$sql" >/tmp/out
      else /bench/table --and EventDate ge "$cutoff" CounterID eq 62 '*' '+@' "${paths[@]}" >/tmp/out; fi
      end=$EPOCHREALTIME
      if [[ $r == 0 && $method == duck ]]; then
        sort /tmp/out >/tmp/expected
        if [[ $shape == Q* ]]; then
          [[ $(wc -l </tmp/out) == 10 ]]
          sha256sum /tmp/expected >&2
          cut -d, -f2 /tmp/out | paste -sd, - >&2
        else cat /tmp/out >&2; fi
      fi
      cmp /tmp/expected <(sort /tmp/out)
      echo "$shape,$r,$method,$(( (10#${end/./}-10#${start/./})/1000 ))"
    done
  done
done
