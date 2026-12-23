reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
paths=(hits/[0-7].parquet)
scale=8
queries=(Q9 Q11 Q14)
if [[ $suite == columnsDistinctGroupsBounded ]]; then queries=(Q11 Q14); fi
if [[ $suite == columnsDistinctGroupsPasses ]]; then queries=(Q13); fi
if [[ $suite == columnsDistinctGroups100 ]]; then
  paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
  scale=100
  queries=(Q13 Q14 Q9 Q11)
fi
printf -v files "'%s'," "${paths[@]}"
for threads in 8 1; do
  if [[ $suite == columnsDistinctGroupsBounded && $threads == 1 ]]; then continue; fi
  if ((scale==100 && threads==1)); then continue; fi
  if [[ $suite == columnsDistinctGroupsPasses && $threads == 1 ]]; then continue; fi
  for q in "${queries[@]}"; do
    if [[ -n ${GROUP_QUERY:-} && $q != "$GROUP_QUERY" ]]; then continue; fi
    name=$q-${scale}m-$threads
    mode='#d10'
    if [[ $suite == columnsDistinctGroupsBounded && ${PASSES:-1} != 1 ]]; then mode="#d${PASSES}:10"; name+="-p$PASSES"; fi
    measure=UserID
    expression='DISTINCT UserID'
    if [[ $q == Q13 ]]; then mode='#10'; measure='*'; expression='*'; fi
    if ((threads==8)); then mode="+$mode"; fi
    case $q in
      Q9) col=RegionID; pred=("$col" nn 0); key=$col; where=true ;;
      Q11|Q13|Q14)
        col=MobilePhoneModel
        if [[ $q != Q11 ]]; then col=SearchPhrase; fi
        pred=(--by "$col" "$col" ne :)
        key="'0x'||hex($col)"
        where="$col<>''" ;;
    esac
    sql="SELECT $key,c FROM (SELECT $col,count($expression) c FROM read_parquet([${files%,}],binary_as_string=true) WHERE $where GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
    if [[ $suite == columnsDistinctGroupsPasses ]]; then
      args=("${pred[@]}" "$measure" "$mode" "${paths[@]}")
      timed_pair
      measure='*2'
      name+=-two-passes
    fi
    args=("${pred[@]}" "$measure" "$mode" "${paths[@]}")
    timed_pair
  done
done
