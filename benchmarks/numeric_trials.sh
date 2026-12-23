reader=/bench/${NUMERIC_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
for threads in 8 1; do
  for dataset in yellow taxi-float; do
    files=("$dataset"/0[1-8].parquet)
    printf -v paths "'%s'," "${files[@]}"
    for shape in distance range same zone; do
      grouped=0
      mode=@
      prefix=()
      suffix=''
      sql='SELECT count(*)'
      first=fare_amount
      condition=(trip_distance ge 5.25)
      predicate='trip_distance>=5.25'
      case $shape in
        range) prefix=(--and fare_amount lt 30.75); predicate+=' AND fare_amount<30.75'; first=tip_amount ;;
        same) first=trip_distance ;;
        zone) grouped=1; mode='#'; prefix=(--by PULocationID)
          sql='SELECT PULocationID,count(*)'; suffix=' GROUP BY 1 ORDER BY 1 NULLS LAST' ;;
      esac
      if ((threads==8)); then mode="+$mode"; fi
      sql+=",sum($first),count($first),min($first)::DOUBLE,max($first)::DOUBLE,avg($first) FROM read_parquet([${paths%,}]) WHERE $predicate$suffix;"
      name=$dataset-$shape-$threads
      args=("${prefix[@]}" "${condition[@]}" "$first" "$mode" "${files[@]}")
      timed_pair
    done
  done
done
