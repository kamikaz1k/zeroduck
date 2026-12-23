# Half-open intervals in signed epoch days and microseconds respectively.
for threads in 1 8; do
  mode=@
  if ((threads==8)); then mode='^@'; fi
  for dataset in tpch taxi; do
    name=$dataset-date-$threads
    if [[ $dataset == tpch ]]; then
      file=decimal/shipdate.parquet
      val=l_extendedprice
      args=(l_shipdate ge '9131&lt9496')
      where="l_shipdate>=DATE '1995-01-01' AND l_shipdate<DATE '1996-01-01'"
    else
      file=yellow/01.parquet
      val=passenger_count
      args=(tpep_pickup_datetime ge '1705276800000000&lt1705881600000000')
      where="tpep_pickup_datetime>=TIMESTAMP '2024-01-15' AND tpep_pickup_datetime<TIMESTAMP '2024-01-22'"
    fi
    args+=("$val" "$mode" "$file")
    sql="SELECT count(*),sum($val),count($val),min($val),max($val),sum($val)::VARCHAR||'/'||count($val)::VARCHAR FROM read_parquet('$file') WHERE $where;"
    timed_pair
  done
done
