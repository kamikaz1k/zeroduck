# Shared, fixed queries for the runtime comparison and attribution tests.
setup() {
  name=$1 threads=$2
  if [[ $threads == 1 ]]; then prefix=''; else prefix='^'; fi
  case $name in
    Q37|Q38|original37|original38)
      if [[ $name == *37 ]]; then key=URL; else key=Title; fi
      if [[ $name == original* ]]; then files=("${ORIGINAL:-/data/hits}"/*.parquet); else files=(projected/*.parquet); fi
      [[ ${#files[@]} == 100 ]]
      printf -v paths "'%s'," "${files[@]}"
      args=(--by "$key" --and EventDate ge '15887&lt15918' --and DontCountHits eq 0 --and IsRefresh eq 0 --and "$key" ne : CounterID eq 62 '*' '+#10' "${files[@]}")
      sql="SELECT '0x'||hex($key),n FROM (SELECT $key,count(*) n FROM read_parquet([${paths%,}]) WHERE CounterID=62 AND EventDate>=15887 AND EventDate<15918 AND DontCountHits=0 AND IsRefresh=0 AND $key<>'' GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      ;;
    taxi)
      files=(taxi/*.parquet)
      [[ ${#files[@]} == 12 ]]
      printf -v paths "'%s'," "${files[@]}"
      [[ $threads == 1 ]] || prefix='+'
      args=(PULocationID lt 100 cents "${prefix}@" "${files[@]}")
      sql="SELECT count(*),sum(cents),count(cents),min(cents),max(cents),sum(cents)::VARCHAR||'/'||count(cents)::VARCHAR FROM read_parquet([${paths%,}]) WHERE PULocationID<100;"
      ;;
    *)
      key=URL; codec=SNAPPY
      if [[ $name == title* ]]; then key=Title; fi
      if [[ $name == raw ]]; then codec=NONE; fi
      files=(decode/"$key"-"$codec"-*.parquet)
      [[ ${#files[@]} == 4 ]]
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}]) WHERE gate=0 AND k<>''"
      if [[ $name == *group ]]; then
        args=(--by k --and k ne : gate eq 0 '*' "${prefix}#1" "${files[@]}")
        sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n $from GROUP BY k ORDER BY n DESC LIMIT 1);"
      else
        args=(--and k ne : gate eq 0 '*' "${prefix}@" "${files[@]}")
        sql="SELECT count(*) $from;"
      fi
      ;;
  esac
}
