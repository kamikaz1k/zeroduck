reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
for scale in 8 100; do
  paths=(hits/[0-7].parquet)
  if ((scale==100)); then
    [[ ${FULL:-0} == 1 ]] || continue
    paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
  fi
  [[ ${#paths[@]} == "$scale" ]]
  printf -v files "'%s'," "${paths[@]}"
  for threads in 8 1; do
    if ((scale==100 && threads==1)); then continue; fi
    name=Q15-${scale}m-$threads
    mode='#c10'
    if ((threads==8)); then mode="+$mode"; fi
    args=(--by SearchPhrase SearchPhrase ne : SearchEngineID "$mode" "${paths[@]}")
    sql="SELECT SearchEngineID,'0x'||hex(SearchPhrase),c FROM (SELECT SearchEngineID,SearchPhrase,count(*) AS c FROM read_parquet([${files%,}],binary_as_string=true) WHERE SearchPhrase<>'' GROUP BY 1,2 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
    timed_pair
  done
done
