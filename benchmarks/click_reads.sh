# One-based positions in ClickBench duckdb/queries.sql.
reader=/bench/${CLICK_READER:-table}
threads=8
files=(hits/[0-7].parquet)
if [[ $suite == columnsClick100 ]]; then files=(hits/[0-9].parquet hits/[0-9][0-9].parquet); fi
printf -v paths "'%s'," "${files[@]}"
from="read_parquet([${paths%,}],binary_as_string=true)"
sha256sum "$reader" >&2
/bench/duckdb --version >&2
run_click() {
  local name=$1 sql=$2 mode=$3
  shift 3
  local args=("$@" '*' "$mode" "${files[@]}")
  timed_pair
}
if [[ $suite == columnsClickKeys ]]; then
  run_click model-frequency "SELECT '0x'||hex(MobilePhoneModel),c FROM (SELECT MobilePhoneModel,count(*) c FROM $from WHERE MobilePhoneModel<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;" +#10 --by MobilePhoneModel MobilePhoneModel ne :
  files=(hits/0.parquet)
  from="read_parquet('hits/0.parquet',binary_as_string=true)"
  for threads in 1 8; do
    mode='#10'
    if ((threads==8)); then mode='+#10'; fi
    run_click Q13-$threads "SELECT '0x'||hex(SearchPhrase),c FROM (SELECT SearchPhrase,count(*) c FROM $from WHERE SearchPhrase<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;" "$mode" --by SearchPhrase SearchPhrase ne :
  done
  exit 0
fi
run_click Q2 "SELECT count(*) FROM $from WHERE AdvEngineID<>0;" +@ AdvEngineID ne 0
run_click Q8 "SELECT AdvEngineID,count(*) FROM $from WHERE AdvEngineID<>0 GROUP BY AdvEngineID ORDER BY count(*) DESC;" +# AdvEngineID ne 0
run_click Q21 "SELECT count(*) FROM $from WHERE URL LIKE '%google%';" +@ URL contains :google
