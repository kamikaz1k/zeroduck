reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
/bench/duckdb --version >&2
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
threads=8
mode='+#10'
name="Q34-8m-8-p${PASSES:-1}"
args=(--by URL URL starts_with : "*${PASSES:-}" "$mode" "${paths[@]}")
sql="SELECT '0x'||hex(URL),c FROM (SELECT URL,count(*) AS c FROM read_parquet([${files%,}]) GROUP BY URL ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
timed_pair
