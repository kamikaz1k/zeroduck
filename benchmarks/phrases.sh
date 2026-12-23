# Sourced by join_trials.sh. Check complete output, including rank order.
reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
phrase_case() {
  local name=$1 threads=$2 col=$3 mode='#10' sql paths
  shift 3
  if ((threads==8)); then mode='+#10'; fi
  if [[ $name == *-rg ]]; then mode="^#10"; fi
  printf -v paths "'%s'," "$@"
  local args=(--by "$col" "$col" ne : '*' "$mode" "$@")
  sql="SELECT '0x'||hex($col),c FROM (SELECT $col,count(*) c FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $col<>'' GROUP BY 1 ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
  timed_pair
}
phrase_case model-8m 8 MobilePhoneModel hits/[0-7].parquet
phrase_case phrase-1m-1 1 SearchPhrase hits/0.parquet
phrase_case phrase-1m-8 8 SearchPhrase hits/0.parquet
if [[ $suite == columnsPhrases ]]; then
  phrase_case phrase-8m-8 8 SearchPhrase hits/[0-7].parquet
  phrase_case phrase-8m-rg 8 SearchPhrase hits/[0-7].parquet
  phrase_case phrase-8m-1 1 SearchPhrase hits/[0-7].parquet
fi
