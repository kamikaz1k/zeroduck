# Original SF1 DECIMAL columns. Price and quantity do not participate in filtering.
files=(measure-decimal/[0-9].parquet)
printf -v paths "'%s'," "${files[@]}"
/bench/duckdb --version >&2
for threads in 1 8; do
  mode=@
  if ((threads==8)); then mode=+@; fi
  for shape in range two; do
    name=sf1-$shape-$threads
    condition='discount>=0.05 AND discount<=0.07'
    extra=()
    if [[ $shape == two ]]; then
      condition+=' AND tax<0.03'
      extra=(--and tax lt 0.03)
    fi
    args=(--also quantity "${extra[@]}" discount ge '0.05&le0.07' price "$mode" "${files[@]}")
    sql='SELECT count(*)'
    for c in price quantity; do
      sql+=",sum($c),count($c),min($c),max($c),sum($c)::VARCHAR||'/'||count($c)::VARCHAR"
    done
    sql+=" FROM read_parquet([${paths%,}]) WHERE $condition;"
    timed_pair
  done
done
