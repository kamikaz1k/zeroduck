# Sample nonempty ASCII search terms once, outside all timed trials.
reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
threads=8
mode='+@'
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
from="read_parquet([${files%,}],binary_as_string=true)"
mapfile -t terms < <(/bench/duckdb -batch -noheader -list -c "SET threads=8; SELECT SearchPhrase FROM $from WHERE regexp_full_match(SearchPhrase,'[A-Za-z0-9]{2,24}') GROUP BY 1 ORDER BY count(*) DESC,1 LIMIT 64;")
[[ ${#terms[@]} == 64 ]]
for n in 2 64; do
  keys=("${terms[@]:0:n}")
  printf -v list '%s,' "${keys[@]}"
  printf -v quoted "'%s'," "${keys[@]}"
  name=phrases-in-$n
  sql="SELECT count(*) FROM $from WHERE SearchPhrase IN (${quoted%,});"
  args=(SearchPhrase in ":${list%,}" '*' "$mode" "${paths[@]}")
  timed_pair
done
name=models-in-2
args=(MobilePhoneModel in :iPad,iPhone '*' "$mode" "${paths[@]}")
sql="SELECT count(*) FROM $from WHERE MobilePhoneModel IN ('iPad','iPhone');"
timed_pair
