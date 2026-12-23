# Sourced from join_trials.sh. Select the winner with a deliberate frequency gap.
reader=/bench/${GROUP_READER:-table}
sha256sum "$reader" >&2
threads=8
for schedule in ${SCHEDULES:-files}; do
  case $schedule in
    files) mode='+#1'; threads=8 ;;
    groups) mode='^#1'; threads=8 ;;
    serial) mode='#1'; threads=1 ;;
    *) exit 2 ;;
  esac
  if [[ $suite == columnsFilteredHits ]]; then
    for col in Title URL; do
      for flag in 0 1; do
        paths=(hits/[0-3].parquet)
        printf -v files "'%s'," "${paths[@]}"
        name="$col-refresh-$flag-$schedule"
        args=(--by "$col" --and "$col" ne : IsRefresh eq "$flag" '*' "$mode" "${paths[@]}")
        sql="SELECT '0x'||hex($col),n FROM (SELECT $col,count(*) n FROM read_parquet([${files%,}]) WHERE IsRefresh=$flag AND $col<>'' GROUP BY 1 ORDER BY n DESC LIMIT 1);"
        timed_pair
        awk -F, '{print $2}' /tmp/ref >&2
      done
    done
    continue
  fi
  for shape in ${SHAPES:-hot spread dict many}; do
    paths=(filtered/"$shape"-*.parquet)
    [[ ${#paths[@]} == 8 ]]
    printf -v files "'%s'," "${paths[@]}"
    for cutoff in ${CUTOFFS:-90 10}; do
      name="$shape-$cutoff-$schedule"
      args=(--by k --and k ne : gate lt "$cutoff" '*' "$mode" "${paths[@]}")
      sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n FROM read_parquet([${files%,}]) WHERE gate<$cutoff AND k<>'' GROUP BY k ORDER BY n DESC LIMIT 1);"
      timed_pair
      cat /tmp/ref >&2
    done
  done
done
