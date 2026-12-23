# Sourced by join_trials.sh. One SELECT versus one v25 or two v24 processes.
/bench/duckdb --version >&2
measure_case() {
  local name=$1-$threads first=$2 second=$3 predicate=$4
  shift 4
  local args=(--also "$second" "$@" "$first" "$mode" "${files[@]}")
  local first_scan=("$@" "$first" "$mode" "${files[@]}")
  local second_scan=("$@" "$second" "$mode" "${files[@]}")
  local paths c sql='SELECT count(*)'
  printf -v paths "'%s'," "${files[@]}"
  for c in "$first" "$second"; do
    sql+=",sum($c),count($c),min($c),max($c),sum($c)::VARCHAR||'/'||count($c)::VARCHAR"
  done
  sql+=" FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $predicate;"
  timed_pair
}
for threads in 8 1; do
  mode=+@
  if ((threads==1)); then mode=@; fi
  files=(hits/[0-7].parquet)
  if [[ $suite == columnsMeasures100 ]]; then
    files=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
    measure_case hits100-search RegionID ResolutionWidth "SearchPhrase<>''" SearchPhrase ne :
    measure_case hits100-url RegionID ResolutionWidth "contains(URL,'google')" URL contains :google
    exit 0
  fi
  measure_case hits-search RegionID ResolutionWidth "SearchPhrase<>''" SearchPhrase ne :
  measure_case hits-url RegionID ResolutionWidth "contains(URL,'google')" URL contains :google
  measure_case hits-two RegionID ResolutionWidth "SearchPhrase<>'' AND CounterID>100" --and CounterID gt 100 SearchPhrase ne :
  measure_case hits-int RegionID UserID 'ResolutionWidth>=1280' ResolutionWidth ge 1280
  files=(sf1/balanced/*.parquet)
  measure_case tpch cents discount 'quantity>=25' quantity ge 25
  files=(yellow/0[1-8].parquet)
  measure_case taxi passenger_count RatecodeID 'payment_type=1' payment_type eq 1
done
files=(decimal/original.parquet)
measure_case decimal price q 'q>=25' q ge 25
