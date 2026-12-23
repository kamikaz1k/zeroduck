#!/bin/bash
# Rotate starts for complete processes, including DuckDB startup. All answers
# materialize and are compared outside the timer. Use a Docker volume at /tmp.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/real
files=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#files[@]} == 100 ]]
sha256sum /bench/table /bench/duckdb >&2
/bench/duckdb --version >&2
printf -v paths "'%s'," "${files[@]}"
echo case,engine,run,ms
for col in SearchPhrase MobilePhoneModel; do
  sql="SET memory_limit='1500MB'; SET threads=8; SET temp_directory='/tmp/spill'; SELECT '0x'||hex($col),c FROM (SELECT $col,count(DISTINCT UserID) c FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $col<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
  for r in {0..3}; do
    case $((r%3)) in
      0) order=(duck baseline join) ;;
      1) order=(baseline join duck) ;;
      2) order=(join duck baseline) ;;
    esac
    for engine in "${order[@]}"; do
      if [[ $engine == duck ]]; then
        cmd=(/bench/duckdb -batch -csv -noheader -c "$sql")
      else
        mode='+#d2:10'
        if [[ $engine == baseline ]]; then mode='+#d10'; fi
        cmd=(/bench/table --by "$col" "$col" ne : UserID "$mode" "${files[@]}")
      fi
      start=$EPOCHREALTIME
      "${cmd[@]}" >/tmp/observed
      end=$EPOCHREALTIME
      [[ $(wc -l </tmp/observed) == 10 ]]
      sort -s -t, -k2,2nr -C /tmp/observed
      if [[ $r == 0 && $engine == duck ]]; then
        sort /tmp/observed >/tmp/ref
        sha256sum /tmp/ref >&2
      fi
      cmp /tmp/ref <(sort /tmp/observed)
      printf '%s,%s,%d,%d\n' "$col" "$engine" "$r" "$((10#${end/./}-10#${start/./}))" | awk -F, '{printf "%s,%s,%s,%.3f\n",$1,$2,$3,$4/1000}'
    done
  done
done
