# Source from join_trials.sh. EventDate is UINT16 epoch days in these shards.
reader=/bench/${PRED_READER:-table}
sha256sum "$reader" >&2
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
threads=8
for col in URL Title; do
  if [[ $col == URL ]]; then q=Q37; else q=Q38; fi
  name="$q-100m-8"
  from="FROM read_parquet([${files%,}]) WHERE CounterID=62 AND EventDate>=15887 AND EventDate<15918 AND DontCountHits=0 AND IsRefresh=0 AND $col<>''"
  filters=(--and EventDate ge '15887&lt15918' --and DontCountHits eq 0 --and IsRefresh eq 0 --and "$col" ne : CounterID eq 62)
  if [[ $suite == columnsChain ]]; then
    mode='+@'
    name="$q-count-100m-8"
    args=("${filters[@]}" '*' "$mode" "${paths[@]}")
    sql="SELECT count(*) $from;"
  elif [[ $job == all ]]; then
    "$reader" --by "$col" "${filters[@]}" '*' '+#' "${paths[@]}" | sort -S 128M >/tmp/actual
    /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex($col),count(*) $from GROUP BY $col;" | sort -S 128M >/tmp/expected
    cmp /tmp/expected /tmp/actual
    echo "$q,$(wc -l </tmp/actual),$(awk -F, '{s+=$2} END{print s}' /tmp/actual),$(sha256sum /tmp/actual | cut -d' ' -f1)"
    continue
  else
    mode='+#10'
    if [[ ${REPORT_SCHEDULE:-files} == groups ]]; then mode='^#10'; name="$q-100m-groups-8"; fi
    args=(--by "$col" "${filters[@]}" '*' "$mode" "${paths[@]}")
    sql="SELECT '0x'||hex($col),n FROM (SELECT $col,count(*) AS n $from GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
  fi
  timed_pair
  if [[ $suite == columnsDistinctGroupsReports ]]; then
    [[ $(wc -l </tmp/ref) == 10 ]]
    if [[ $q == Q37 ]]; then expected=df92e90d7f09138e0d272f4718ab6539e4dd20341a999c9bfe9de0c3e8a07313
    else expected=b5d8ec05f7bb0312a91da7ac13ba724e2d62595be8c14076d9c6129c18b04b00; fi
    [[ $(sort /tmp/ref | sha256sum | cut -d' ' -f1) == "$expected" ]]
  fi
  sort /tmp/ref | sha256sum >&2
  awk -F, '{print $NF}' /tmp/ref | paste -sd, - >&2
done
