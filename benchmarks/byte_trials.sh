# Sourced by join_trials.sh to use its resident CLI and checked timing loop.
threads=1
mode=@
files=(hits/0.parquet)
if [[ $suite == byte8 || $suite == byteText ]]; then threads=8; mode=+@; files=(hits/[0-7].parquet); fi
byte_case() {
  local name=$1 column=$2 op=$3 literal=$4 condition=$5 paths sql
  local args=("$column" "$op" ":$literal" ResolutionWidth "$mode" "${files[@]}")
  printf -v paths "'%s'," "${files[@]}"
  sql="SELECT count(*),sum(ResolutionWidth),count(ResolutionWidth),min(ResolutionWidth),max(ResolutionWidth),sum(ResolutionWidth)::varchar||'/'||count(ResolutionWidth)::varchar FROM read_parquet([${paths%,}]) WHERE $condition;"
  if [[ $suite == byteText ]]; then
    sql="${sql/]) WHERE/],binary_as_string=true) WHERE}"
  fi
  timed_pair
}
if [[ $suite == byteFixed* || $suite == byteLayout* ]]; then
  baseline=/bench/byte-v15
  files=(hits/[0-7].parquet)
  if [[ $suite == byteFixed8 ]]; then threads=8; mode=+@; fi
  if [[ $suite == byteLayout* ]]; then
    threads=8; mode=+@; baseline=$reader
    files=("projected-${suite#byteLayout}"/[0-7].parquet)
    sha256sum hits/[0-7].parquet >&2
  fi
  sha256sum "$baseline" "${files[@]}" >&2
  if [[ $suite == byteFixedModel ]]; then
    byte_case membership MobilePhoneModel in 'iPad,iPhone' "MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)"
    exit 0
  fi
  byte_case URL-empty URL eq '' "URL=''::BLOB"
  byte_case URL-present URL ne '' "URL<>''::BLOB"
  byte_case Title-empty Title eq '' "Title=''::BLOB"
  byte_case prefix URL starts_with 'http://' "starts_with(decode(URL),'http://')"
  byte_case membership MobilePhoneModel in 'iPad,iPhone' "MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)"
  byte_case substring URL contains 'news' "contains(decode(URL),'news')"
  exit 0
fi
baseline=/bench/control-v14
sha256sum "$baseline" /bench/string-scalar "${files[@]}" >&2
if [[ $suite == byteText ]]; then
  byte_case URL-empty URL eq '' "URL=''"
  baseline=/bench/string-scalar
  byte_case prefix URL starts_with 'http://' "starts_with(URL,'http://')"
  byte_case membership MobilePhoneModel in 'iPad,iPhone' "MobilePhoneModel IN ('iPad','iPhone')"
  byte_case substring URL contains 'news' "contains(URL,'news')"
  exit 0
fi
for col in URL Title; do
  byte_case "$col-empty" "$col" eq '' "$col=''::BLOB"
  byte_case "$col-present" "$col" ne '' "$col<>''::BLOB"
done
baseline=/bench/string-scalar
byte_case prefix URL starts_with 'http://' "starts_with(decode(URL),'http://')"
byte_case membership MobilePhoneModel in 'iPad,iPhone' "MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)"
byte_case substring URL contains 'news' "contains(decode(URL),'news')"
if [[ $suite == byte1 ]]; then
  baseline=/bench/control-v14
  for codec in none snappy; do
    files=("string-$codec.parquet")
    for col in URL Title; do
      byte_case "$col-$codec" "$col" eq '' "$col=''::BLOB"
    done
  done
fi
