#!/bin/bash
# Extra instrumentation in a separate run only. No timings from this script
# enter the comparison. Report per-argument open counts and group entries.
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/trace-{bound,grouped,capped,paged} .
layout=${1:-u32}
[[ $layout == u32 || $layout == m32 ]]
files=("$layout"/*.parquet)
mkdir -p profiles-admin
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for engine in D DI;do
  taskset -c 0-3 /store/parquet/duckdb -batch -bail -csv -noheader -nullvalue NULL <"/inputs/ml32/profiles/$layout-$engine.sql" >"$tmp/answers"
  printf 'answers %s\n' "$engine"
  cat "$tmp/answers"
  printf 'end\n'
  while read -r profile;do
    printf 'duck %s %s ' "$engine" "$profile"
    tr -d '\n' <"profiles-admin/$profile.json"
    echo
  done <"/inputs/ml32/profiles/cases"
done
while IFS=$'\t' read -r id family keys pred; do
  base="select count(*),sum(rating_x2) from t"
  if [[ $pred != - ]];then base="$base where $pred";fi
  for engine in Z ZI ZG ZC ZP;do
    reader=./trace-bound
    locator=""
    if [[ $engine == ZI ]];then locator="movie_id:$layout.zdi";fi
    if [[ $engine == ZG || $engine == ZC || $engine == ZP ]];then
      if [[ $layout == m32 ]];then continue;fi
      reader=./trace-grouped;locator="movie_id:$layout.zdi.zdg"
      if [[ $engine == ZC ]];then reader=./trace-capped;fi
      if [[ $engine == ZP ]];then reader=./trace-paged;locator="movie_id:$layout.zdi.zdp";fi
    fi
    answer=$(taskset -c 0-3 "$reader" --sql "$base" "$locator" '' "${files[@]}" 2>"$tmp/trace")
    [[ $(wc -c <"$tmp/trace") -gt 0 && $(( $(wc -c <"$tmp/trace") % 16 )) == 0 ]]
    counts=$(od -An -w16 -tu8 -v "$tmp/trace"|awk '$1==0{g++;next}$1==1{p++;r+=$2;next}{f++;x[$1]++}END{print f,length(x),g+0,p+0,r+0}')
    echo "zero $engine $id $answer $counts"
  done
done </inputs/ml32/profiles/requests
