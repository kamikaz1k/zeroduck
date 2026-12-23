reader=/bench/${DOUBLE_READER:-table}
/bench/duckdb --version >&2
files=(yellow/0[1-8].parquet)
printf -v paths "'%s'," "${files[@]}"
for threads in 8 1; do
  for shape in fare pair distance grouped grouped-pair; do
    grouped=0
    mode=@
    first=fare_amount
    second=''
    condition=(payment_type eq 1)
    predicate='payment_type=1'
    prefix=()
    suffix=''
    sql='SELECT count(*)'
    case $shape in
      pair) second=tip_amount; prefix=(--also "$second") ;;
      distance) first=trip_distance; condition=(PULocationID eq 132); predicate='PULocationID=132' ;;
      grouped*) grouped=1; mode='#'; prefix=(--by PULocationID)
        if [[ $shape == grouped-pair ]]; then second=tip_amount; prefix=(--also tip_amount --by PULocationID); fi
        sql='SELECT PULocationID,count(*)'; suffix=' GROUP BY 1 ORDER BY 1 NULLS LAST' ;;
    esac
    if ((threads==8)); then mode="+$mode"; fi
    for c in "$first" $second; do
      sql+=",sum($c),count($c),min($c),max($c),avg($c)"
    done
    sql+=" FROM read_parquet([${paths%,}]) WHERE $predicate$suffix;"
    name=$shape-$threads
    args=("${prefix[@]}" "${condition[@]}" "$first" "$mode" "${files[@]}")
    timed_pair
  done
done
