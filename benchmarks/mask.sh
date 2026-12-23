# Paired exact scalar results across sparse and dense masks.
reader=/bench/${MASK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
mask_case() {
  local name=$1-$threads key=$2 val=$3 first=$4 second=$5
  local args=(--also "$second" "$key" eq "$val" "$first" "$mode" "${files[@]}")
  local paths c sql='SELECT count(*)'
  printf -v paths "'%s'," "${files[@]}"
  for c in "$first" "$second"; do
    sql+=",sum($c),count($c),min($c),max($c),sum($c)::VARCHAR||'/'||count($c)::VARCHAR"
  done
  sql+=" FROM read_parquet([${paths%,}]) WHERE $key=$val;"
  timed_pair
}
for threads in 1 8; do
  mode=@
  if ((threads==8)); then mode=+@; fi
  for order in scattered clustered dense; do
    files=(selectivity/$order.parquet)
    mask_case "$order" k 1 v w
  done
  files=(hits/[0-7].parquet)
  mask_case hits-rare RegionID 1 UserID ResolutionWidth
  mask_case hits-mixed ResolutionWidth 1280 RegionID UserID
  files=(sf1/balanced/*.parquet)
  mask_case tpch-small quantity 1 cents discount
  files=(yellow/0[1-8].parquet)
  mask_case taxi-rare PULocationID 1 passenger_count RatecodeID
  mask_case taxi-airport PULocationID 132 passenger_count RatecodeID
  mask_case taxi-mixed payment_type 1 passenger_count RatecodeID
done
