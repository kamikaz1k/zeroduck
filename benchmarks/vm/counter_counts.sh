#!/bin/bash
# Separate diagnostic runs. Check each worker, each selected row and DuckDB.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(meter-base meter-wide meter-half counter-meter)
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/{meter-*,counter-meter} >&2
echo case,reader,repeat,worker,selected,flushed,conflicts,shared,expected
cases='check-country check-minor check-pages report-Q15-8 report-Q15-100'
cases+=' mix-high mix-dense mix-low mix-long mix-many mix-both'
cases+=' composite-one composite-sparse composite-hot composite-wide'
for item in ${CASES:-$cases}; do
  case "$item" in
    check-country|check-minor|check-pages) alternate_setup "$item" ;;
    report-Q15-*|mix-*|composite-*) scan_setup "$item" ;;
    *) exit 2 ;;
  esac
  [[ $rank_field == 3 && ${args[0]} == --by && ${args[3]} == ne && ${args[4]} == : ]]
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  canonicalize_rank "$tmp/oracle"
  printf -v file_list "'%s'," "${files[@]}"
  query="SELECT count(*) FROM read_parquet([${file_list%,}]) WHERE ${args[1]}<>''::BLOB"
  expected=$(./duckdb -batch -bail -csv -noheader -c "SET threads=8; $query")
  [[ $expected =~ ^[0-9]+$ && $expected -gt 0 ]]
  echo "$item $expected $(sha256sum <"$tmp/oracle")" >&2
  for ((r=1;r<=${REPEATS:-4};r++)); do
    for exe in "${readers[@]}"; do
      timeout 120 "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
      canonicalize_rank "$tmp/out"
      cmp "$tmp/oracle" "$tmp/out"
      [[ $(wc -c <"$tmp/trace") == 256 ]]
      od -tu8 -An -w32 -v "$tmp/trace" | awk -v p="$item,$exe,$r" -v exe="$exe" -v n="$expected" '
        NF!=4 || $2+$4>$1 || $3>$1 || $4>$3 {bad=1}
        (exe=="meter-base" || exe=="meter-wide") && $3!=$4 {bad=1}
        {total+=$1;print p "," NR-1 "," $1 "," $2 "," $3 "," $4 "," n}
        END {if (bad || NR!=8 || total!=n) exit 1}'
    done
  done
done
