reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
for threads in 8 1; do
  mode='@'
  if ((threads==8)); then mode='+@'; fi
  for q in Q5 Q6; do
    if [[ -n ${DISTINCT_QUERY:-} && $q != "$DISTINCT_QUERY" ]]; then continue; fi
    if [[ $q == Q5 ]]; then col=UserID; pred=(nn 0); else col=SearchPhrase; pred=(starts_with :); fi
    paths=(hits/[0-7].parquet)
    name=$q-8m-$threads
    if [[ $suite == columnsDistinct100 ]]; then
      if ((threads==1)); then continue; fi
      paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
      name=$q-100m-$threads
    fi
    printf -v files "'%s'," "${paths[@]}"
    measure='%'
    if [[ $suite == columnsDistinctPasses ]]; then
      if ((threads==1)); then continue; fi
      measure='%2'
      name+=-two-passes
    fi
    args=("$col" "${pred[@]}" "$measure" "$mode" "${paths[@]}")
    sql="SELECT count(DISTINCT $col) FROM read_parquet([${files%,}]);"
    timed_pair
  done
done
