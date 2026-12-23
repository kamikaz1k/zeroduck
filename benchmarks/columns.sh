# Sourced by join_trials.sh. Include full ordered CSV materialization on both arms.
reader=/bench/table
files=(hits/[0-7].parquet)
sha256sum "$reader" "${files[@]}" >&2
printf -v paths "'%s'," "${files[@]}"
column_case() {
  local name=$1 predicate=$2
  shift 2
  local args=("$@" ResolutionWidth "$mode" "${files[@]}")
  local sql="SELECT RegionID,count(*),sum(ResolutionWidth),count(ResolutionWidth),min(ResolutionWidth),max(ResolutionWidth),sum(ResolutionWidth)::varchar||'/'||count(ResolutionWidth)::varchar FROM read_parquet([${paths%,}]) WHERE $predicate GROUP BY RegionID ORDER BY RegionID NULLS LAST;"
  timed_pair
}
for threads in 8 1; do
  mode='#'
  if ((threads==8)); then mode='+#'; fi
  if [[ $suite == columnsGroup ]]; then
    column_case prefix-$threads "starts_with(decode(URL),'http://')" --by RegionID URL starts_with :http://
    column_case model-$threads "MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)" --by RegionID MobilePhoneModel in :iPad,iPhone
    column_case width-$threads 'ResolutionWidth>=1280' --by RegionID ResolutionWidth ge 1280
  elif [[ $suite == columnsFour ]]; then
    column_case four-$threads "starts_with(decode(URL),'http://') AND MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)" --by RegionID --and MobilePhoneModel in :iPad,iPhone URL starts_with :http://
  else
    column_case and-$threads "starts_with(decode(URL),'http://') AND ResolutionWidth>=1280" --by RegionID --and ResolutionWidth ge 1280 URL starts_with :http://
    column_case or-$threads "MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB) OR ResolutionWidth<800" --by RegionID --or ResolutionWidth lt 800 MobilePhoneModel in :iPad,iPhone
  fi
done
