#!/bin/bash
# Alternate the complete reader process with a resident DuckDB session.
set -euo pipefail
cd /bench/real
export LC_ALL=C HOME=/tmp
suite=${2:-original}
count_field=2
if [[ $suite == columnsDistinctGroupsComposite ]]; then count_field=3; fi
reader=/bench/join
if [[ $suite == grouped ]]; then reader=/bench/join-by; fi
if [[ $suite == byte* || $suite == columns* ]]; then reader=/bench/table; fi
if [[ $suite == columnsMeasures* ]]; then reader=/bench/${MEASURES_READER:-table}; fi
sha256sum "$reader" /bench/duckdb >&2
if [[ $suite == original ]]; then sha256sum ../join-tests/{zones,regions,discounts}* >&2; fi
if [[ ${1:-} == profile && $suite == columnsDecode ]]; then
  echo case,pc,samples
elif [[ ${1:-} == all && ( $suite == columnsDistinctGroupsReports || $suite == columnsDecode ) ]]; then
  echo case,groups,rows,sha256
elif [[ ${1:-} == *memory ]]; then
  echo case,peak_total_pss_kib,peak_total_anon_pss_kib,max_processes,samples
else
  echo case,engine,run,ms
fi
memory() {
  local command=("$reader" "${args[@]}")
  if [[ $job == duck-memory ]]; then
    command=(/bench/duckdb -batch -csv -noheader -nullvalue NULL -c "SET threads=$threads; $sql")
  fi
  "${command[@]}" >/tmp/measured &
  local parent=$! peak=0 anon=0 n=0 max=0 pid k v rest
  while [[ -r /proc/$parent/status ]]; do
    local children='' pss=0 private=0 count=0
    # A partition coordinator can own a scan process with workers of its own.
    local pids=("$parent") index=0
    while ((index < ${#pids[@]})); do
      pid=${pids[index++]}
      children=''
      read -r children 2>/dev/null </proc/$pid/task/$pid/children || true
      if [[ -n $children ]]; then pids+=($children); fi
      while read -r k v rest; do
        case $k in
          Pss:) pss=$((pss+v)); count=$((count+1)) ;;
          Pss_Anon:) private=$((private+v)) ;;
        esac
      done 2>/dev/null </proc/$pid/smaps_rollup || true
    done
    if ((pss>peak)); then peak=$pss; fi
    if ((private>anon)); then anon=$private; fi
    if ((count>max)); then max=$count; fi
    n=$((n+1))
    sleep .002
  done
  wait "$parent"
  if [[ $suite == columnsDistinctGroups* ]]; then
    sort -t, -k$count_field,${count_field}nr -s -C /tmp/measured
    cmp <(sort /tmp/ref) <(sort /tmp/measured)
  else
    cmp /tmp/ref /tmp/measured
  fi
  echo "$name,$peak,$anon,$max,$n"
  (( peak>0 ))
}
pair() {
  local name=$1 dim=../join-tests/$2 key=$3 limit=$4 measure=$5 mode=$6
  shift 6
  local args=("$dim" dk nn 0 "$key" lt "$limit" "$measure" "$mode" "$@")
  local paths threads=8 sql
  if [[ $mode == '#' ]]; then threads=1; fi
  printf -v paths "'%s'," "$@"
  sql="SELECT count(*),sum($measure),count($measure),min($measure),max($measure),sum($measure)::varchar||'/'||count($measure)::varchar FROM read_parquet([${paths%,}],hive_partitioning=false) f INNER JOIN read_parquet('$dim') d ON f.$key=d.dk WHERE d.dk IS NOT NULL AND f.$key<$limit;"
  if [[ $reader == /bench/join-by ]]; then
    args=(--by attr "${args[@]}")
    sql="${sql/SELECT /SELECT d.attr,}"
    sql="${sql%;} GROUP BY d.attr ORDER BY d.attr NULLS LAST;"
  fi
  local baseline=/bench/key-merge
  if [[ ${BASELINE:-} == reduced ]]; then baseline=/bench/reduced; fi
  if [[ ${BASELINE:-} == eager ]]; then baseline=/bench/eager; fi
  if [[ ${BASELINE:-} == bound ]]; then baseline=/bench/bound; fi
  if [[ $suite == hint ]]; then baseline=/bench/nohint-join; fi
  if [[ $reader == /bench/join-by ]]; then baseline+=-by; fi
  if [[ $suite == shared ]]; then local reader=/bench/shared-by baseline=/bench/join-by; fi
  timed_pair
}
timed_pair() {
  echo "$name $mode $sql" >&2
  "$reader" "${args[@]}" >/tmp/ref
  sha256sum /tmp/ref >&2
  if [[ $job == verify && $suite == columnsDistinctGroups* ]]; then
    /bench/duckdb -batch -csv -noheader -nullvalue NULL -c "SET threads=$threads; $sql" >/tmp/trial
    for file in /tmp/ref /tmp/trial; do
      [[ $(wc -l <"$file") == 10 ]]
      sort -t, -k$count_field,${count_field}nr -s -C "$file"
    done
    cmp <(sort /tmp/ref) <(sort /tmp/trial)
    echo "$name matched ten ordered counts and the complete set of keys"
    cat /tmp/ref
    return
  fi
  if [[ $job == old-memory ]]; then local reader=$baseline; fi
  if [[ $job == *memory ]]; then memory; return; fi
  coproc RESIDENT { stdbuf -oL -eL /bench/duckdb -batch -csv -noheader -nullvalue NULL 2>&1; }
  local pid=$RESIDENT_PID input=${RESIDENT[1]} output=${RESIDENT[0]}
  printf "SET threads=%s;\nSELECT current_setting('threads');\n.timer on\n" "$threads" >&"$input"
  read -r -t 30 answer <&"$output"
  [[ $answer == "$threads" ]]
  for r in {0..7}; do
    order=(join duck)
    if ((r%2)); then order=(duck join); fi
    if [[ -n ${COMPARE_READER:-} || $suite == byte* || $suite == selectivity || $suite == hint || $suite == sparse || $suite == public || $suite == reduce || $suite == controls || $suite == shared ]]; then
      case $((r%3)) in
        0) order=(join duck baseline) ;;
        1) order=(baseline join duck) ;;
        2) order=(duck baseline join) ;;
      esac
    fi
    for bin in "${order[@]}"; do
      if [[ $bin == duck && ( $suite == controls || $suite == shared || $suite == columns* ) ]]; then
        start=$EPOCHREALTIME
        printf '.timer off\n.once /tmp/trial\n%s\n.print DONE\n' "$sql" >&"$input"
        read -r -t 60 line <&"$output"
        end=$EPOCHREALTIME
        [[ $line == DONE ]]
        echo "$name,duck,$r,$((10#${end/./}-10#${start/./}))" | awk -F, '{printf "%s,%s,%s,%.3f\n",$1,$2,$3,$4/1000}'
      elif [[ $bin == duck ]]; then
        printf '%s\n.print DONE\n' "$sql" >&"$input"
        timer=''
        while IFS= read -r -t 60 line <&"$output"; do
          case $line in
            DONE) break ;;
            'Run Time'*) timer=$line ;;
            *) echo "$line" ;;
          esac
        done >/tmp/trial
        [[ $line == DONE && -n $timer ]]
        awk -v key="$name" -v r="$r" '{printf "%s,duck,%d,%.3f\n",key,r,$5*1000}' <<<"$timer"
      else
        local exe=$reader
        if [[ $bin == baseline ]]; then exe=$baseline; fi
        local trial_args=("${args[@]}")
        if [[ $suite == columnsDistinctGroupsBuckets && $bin == baseline ]]; then trial_args[5]="*"; fi
        if [[ $suite == byteLayout* && $bin == baseline ]]; then
          trial_args=("${args[@]:0:5}" hits/[0-7].parquet)
        fi
        if [[ $suite == columnsMeasures* && $bin == baseline ]]; then
          start=$EPOCHREALTIME
          "$exe" "${first_scan[@]}" >/tmp/first
          "$exe" "${second_scan[@]}" >/tmp/second
          end=$EPOCHREALTIME
          read -r left </tmp/first
          read -r right </tmp/second
          [[ ${left%%,*} == "${right%%,*}" ]]
          printf '%s,%s\n' "$left" "${right#*,}" >/tmp/trial
        else
          start=$EPOCHREALTIME
          "$exe" "${trial_args[@]}" >/tmp/trial
          end=$EPOCHREALTIME
        fi
        printf '%s,%s,%d,%d\n' "$name" "$bin" "$r" "$((10#${end/./}-10#${start/./}))" | awk -F, '{printf "%s,%s,%s,%.3f\n",$1,$2,$3,$4/1000}'
      fi
      if [[ $suite == columnsDouble* ]]; then
        awk -F, -v grouped="$grouped" -f /scripts/double_check.awk /tmp/ref /tmp/trial
      elif [[ $suite == columnsDistinctGroups* ]]; then
        sort -t, -k$count_field,${count_field}nr -s -C /tmp/trial
        sort -t, -k$count_field,${count_field}nr -s -C /tmp/ref
        cmp <(sort /tmp/ref) <(sort /tmp/trial)
      else
        cmp /tmp/ref /tmp/trial
      fi
    done
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
}
job=${1:-time}
if [[ -n ${COMPARE_READER:-} ]]; then
  baseline=/bench/$COMPARE_READER
  sha256sum "$baseline" >&2
fi
if [[ $suite == columnsDoubleNumeric ]]; then source /scripts/numeric_trials.sh; exit 0; fi
if [[ $suite == columnsDouble* ]]; then source /scripts/double_trials.sh; exit 0; fi
if [[ $suite == columnsByteReuse ]]; then source /scripts/byte_reuse.sh; exit 0; fi
if [[ $suite == columnsRanges ]]; then source /scripts/measure_ranges.sh; exit 0; fi
if [[ $suite == columnsMask* ]]; then source /scripts/mask.sh; exit 0; fi
if [[ $suite == columnsMeasures* ]]; then source /scripts/measures.sh; exit 0; fi
if [[ $suite == columnsChain || $suite == columnsDistinctGroupsReports ]]; then source /scripts/predicate_trials.sh; exit 0; fi
if [[ $suite == columnsDecode ]]; then source /scripts/decode_trials.sh; exit 0; fi
if [[ $suite == columnsCopy ]]; then source /scripts/copy_trials.sh; exit 0; fi
if [[ $suite == columnsWriter ]]; then source /scripts/writer_trials.sh; exit 0; fi
if [[ $suite == columnsFiltered* ]]; then source /scripts/filtered_trials.sh; exit 0; fi
if [[ $suite == columnsPageViews ]]; then source /scripts/pageview_trials.sh; exit 0; fi
if [[ $suite == columnsDistinctGroupsBuckets ]]; then source /scripts/bucket_trials.sh; exit 0; fi
if [[ $suite == columnsDistinctGroupsURL ]]; then source /scripts/url_trials.sh; exit 0; fi
if [[ $suite == columnsDistinctGroupsComposite ]]; then source /scripts/composite_trials.sh; exit 0; fi
if [[ $suite == columnsDistinctGroups* ]]; then source /scripts/distinct_groups.sh; exit 0; fi
if [[ $suite == columnsReuse ]]; then source /scripts/probes/controls.sh; exit 0; fi
if [[ $suite == columnsDistinct* ]]; then source /scripts/distinct.sh; exit 0; fi
if [[ $suite == columnsMembership ]]; then source /scripts/in_real.sh; exit 0; fi
if [[ $suite == columnsStress ]]; then source /scripts/string_stress.sh; exit 0; fi
if [[ $suite == columnsDecimal ]]; then source /scripts/decimal_trials.sh; exit 0; fi
if [[ $suite == columnsDates ]]; then source /scripts/date_trials.sh; exit 0; fi
if [[ $suite == columnsSkew ]]; then source /scripts/skew.sh; exit 0; fi
if [[ $suite == columnsPhrases* ]]; then source /scripts/phrases.sh; exit 0; fi
if [[ $suite == columnsClick* ]]; then source /scripts/click_reads.sh; exit 0; fi
if [[ $suite == columns* ]]; then source /scripts/columns.sh; exit 0; fi
if [[ $suite == byte* ]]; then
  source /scripts/byte_trials.sh
  exit 0
fi
if [[ $suite == strings || $suite == strings8 ]]; then
  reader=/bench/control-v14
  files=(hits/0.parquet)
  threads=1
  mode=@
  if [[ $suite == strings8 ]]; then files=(hits/[0-7].parquet); threads=8; mode=+@; fi
  sha256sum "$reader" "${files[@]}" >&2
  printf -v paths "'%s'," "${files[@]}"
  for spec in "MobilePhoneModel eq iPad" "UTMSource eq ad_cpamarketin" "SearchPhrase ne" "URL eq" "Title ne"; do
    read -r name op value <<<"$spec"
    args=("$name" "$op" ":$value" ResolutionWidth "$mode" "${files[@]}")
    cmpop='='
    if [[ $op == ne ]]; then cmpop='<>'; fi
    sql="SELECT count(*),sum(ResolutionWidth),count(ResolutionWidth),min(ResolutionWidth),max(ResolutionWidth),sum(ResolutionWidth)::varchar||'/'||count(ResolutionWidth)::varchar FROM read_parquet([${paths%,}]) WHERE $name $cmpop '$value'::BLOB;"
    timed_pair
  done
  exit 0
fi
if [[ $suite == shared ]]; then
  reader=/bench/join-by
  sha256sum /bench/{shared-by,join-by} >&2
  for n in d131072 duplicate wide unique; do
    pair "$n" scale/$n.parquet fk 262144 amount '+#' ../join-tests/scale/random131072-*.parquet
  done
  exit 0
fi
if [[ $suite == controls ]]; then
  files=(../join-tests/scale/random131072-*.parquet)
  for kind in global grouped; do
    if [[ $kind == grouped ]]; then reader=/bench/join-by; fi
    pair "$kind-serial" scale/d131072.parquet fk 262144 amount '#' "${files[@]}"
    pair "$kind-selective" scale/d131072.parquet fk 10 amount '+#' "${files[@]}"
    pair "$kind-dynamic" scale/d131072.parquet fk 262144 amount '^#' "${files[@]}"
  done
  for n in duplicate wide unique; do
    pair "$n" scale/$n.parquet fk 262144 amount '+#' "${files[@]}"
  done
  exit 0
fi
if [[ $suite == selectivity ]]; then
  sha256sum /bench/{eager,eager-by,join,join-by} >&2
  for kind in global grouped; do
    if [[ $kind == grouped ]]; then reader=/bench/join-by; fi
    for limit in 10 4096 16384 262144; do
      pair "$kind-limit-$limit" scale/d131072.parquet fk "$limit" amount '+#' ../join-tests/scale/random131072-*.parquet
    done
  done
  exit 0
fi
if [[ $suite == hint ]]; then
  sha256sum /bench/{nohint-join,nohint-join-by,join,join-by} >&2
  for kind in global grouped; do
    if [[ $kind == grouped ]]; then reader=/bench/join-by; fi
    for limit in 10 262144; do
      pair "$kind-limit-$limit" scale/d131072.parquet fk "$limit" amount '+#' ../join-tests/scale/random131072-*.parquet
    done
  done
  exit 0
fi
if [[ $suite == sparse ]]; then
  for kind in global grouped; do
    if [[ $kind == grouped ]]; then reader=/bench/join-by; fi
    pair "$kind-sparse" scale/sparse.parquet fk 9223372036854775807 amount '+#' ../join-tests/scale/sparse-*.parquet
  done
  exit 0
fi
if [[ $suite == reduce ]]; then
  base=${BASELINE:-key-merge}
  sha256sum "/bench/$base" "/bench/$base-by" /bench/{join,join-by} >&2
  for kind in global grouped; do
    if [[ $kind == grouped ]]; then reader=/bench/join-by; fi
    for n in 256 32768 131072; do
      layouts=(random)
      if [[ $n == 131072 ]]; then layouts+=(ordered hot miss); fi
      for layout in "${layouts[@]}"; do
        pair "$kind-$layout-$n" scale/d$n.parquet fk 262144 amount '+#' ../join-tests/scale/"$layout$n-"*.parquet
      done
    done
  done
  exit 0
fi
if [[ $suite == scale || $suite == grouped ]]; then
  for n in 256 4096 32768 131072; do
    layouts=(random ordered)
    if [[ $n == 131072 ]]; then layouts+=(hot miss); fi
    if [[ $suite == grouped && $n != 131072 ]]; then continue; fi
    for layout in "${layouts[@]}"; do
      for w in 1 8; do
        mode='#'
        if [[ $w == 8 ]]; then mode='+#'; fi
        pair "$layout-$n-$w" scale/d$n.parquet fk 262144 amount "$mode" ../join-tests/scale/"$layout$n-"*.parquet
      done
    done
  done
  exit 0
fi
if [[ $suite == public ]]; then
  sha256sum "/bench/${BASELINE:-key-merge}" ../join-tests/{zones,regions,discounts} >&2
  pair taxi zones PULocationID 100 passenger_count '+#' yellow/*.parquet
  pair click regions RegionID 1000 ResolutionWidth '+#' hits/*.parquet
  pair sf10 discounts discount 8 cents '+#' sf10/balanced/*.parquet
  exit 0
fi
pair taxi1 zones PULocationID 100 passenger_count '#' yellow/*.parquet
pair taxi zones PULocationID 100 passenger_count '+#' yellow/*.parquet
pair taxi_dup zones-dup PULocationID 100 passenger_count '+#' yellow/*.parquet
pair hits regions RegionID 1000 ResolutionWidth '+#' hits/[0-7].parquet
pair click regions RegionID 1000 ResolutionWidth '+#' hits/*.parquet
pair sf1 discounts discount 8 cents '+#' sf1/balanced/*.parquet
pair sf10 discounts discount 8 cents '+#' sf10/balanced/*.parquet
pair skew discounts discount 8 cents '^#' sf10/skew/*.parquet
pair skew_dup discounts-dup discount 8 cents '^#' sf10/skew/*.parquet
