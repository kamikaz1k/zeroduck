#!/bin/bash
# Guest-only single-table controls, outside the DuckDB score. Use both
# launch names for both binaries. All four commands see the same files.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/clock.sh
dir=$1 direction=$2
[[ $direction == forward || $direction == reverse ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd /store/parquet
mkdir "$tmp"/{a,b}
cp "$dir/guard" "$tmp/guard"
cp /binset/sql-buffered "$tmp/a/sql"
cp /binset/sql-bounded "$tmp/a/base"
cp /binset/sql-bounded "$tmp/b/sql"
cp /binset/sql-buffered "$tmp/b/base"
programs=(a/sql a/base b/sql b/base)
names=(new-sql old-base old-sql new-base)
plan=(0123 1302 2031 3210)
echo "isolation $direction 4" >&2
(cd "$tmp"; sha256sum guard "${programs[@]}") >&2
# Positive control. Only the diagnostic must reject this genuine join.
statement='SELECT count(*) FROM t a JOIN t b ON a.customer_id=b.customer_id'
for exe in a/sql a/base guard; do
  status=0
  "$tmp/$exe" --sql "$statement" '' '' "$dir/orders.parquet" > "$tmp/result" || status=$?
  if [[ $exe == guard ]]; then
    [[ $status == 2 && ! -s "$tmp/result" ]]
  else
    [[ $status == 0 && $(cat "$tmp/result") == 4 ]]
  fi
done
echo 'join control accepted twice, diagnostic rejected' >&2
clock_start
echo case,round,position,engine,us
cat /scripts/sql/{cases,other}.tsv > "$tmp/cases"
if [[ $direction == reverse ]]; then tac "$tmp/cases" > "$tmp/back"; mv "$tmp/back" "$tmp/cases"; fi
checked=0
while IFS=$'\t' read -r item expected query; do
  if [[ $item == check-* ]]; then
    alternate_setup "$item"
    printf -v paths "'%s'," "${files[@]}"
    relation="read_parquet([${paths%,}])"
    sql=${query/ FROM t/ FROM $relation}
  else
    scan_setup "$item"
  fi
  "$tmp/guard" --sql "$sql" '' '' "${files[@]}" > "$tmp/want"
  if ((rank_field)); then canonicalize_rank "$tmp/want"; fi
  answer=$(sha256sum <"$tmp/want")
  [[ ${answer%% *} == "$expected" ]]
  digest=$(printf %s "$sql" | sha256sum)
  echo "checked $item ${digest%% *} $expected" >&2
  for ((trial=0;trial<=4;trial++)); do
    order=3210
    if ((trial)); then order=${plan[trial-1]}; fi
    for ((seat=0;seat<4;++seat)); do
      index=${order:seat:1}
      exe=$tmp/${programs[index]}
      : >"$tmp/result"
      clock_now
      start=$stamp
      "$exe" --sql "$sql" '' '' "${files[@]}" > "$tmp/result"
      clock_now
      us=$((stamp-start))
      (( us>0 ))
      if ((rank_field)); then canonicalize_rank "$tmp/result"; fi
      cmp "$tmp/want" "$tmp/result"
      echo "$item,$trial,$seat,${names[index]},$us"
    done
  done
  ((++checked))
done < "$tmp/cases"
clock_stop
[[ $checked == 32 ]]
echo "complete $checked" >&2
