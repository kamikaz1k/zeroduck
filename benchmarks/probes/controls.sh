reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
threads=8
for kind in runs shuffled; do
  paths=(reuse/"$kind"-*.parquet)
  printf -v files "'%s'," "${paths[@]}"
  from="read_parquet([${files%,}])"
  name=$kind-users
  mode='+@'
  args=(u nn 0 % "$mode" "${paths[@]}")
  sql="SELECT count(DISTINCT u) FROM $from;"
  timed_pair
  name=$kind-pairs
  mode='+#d'
  args=(k nn 0 u "$mode" "${paths[@]}")
  sql="SELECT k,count(DISTINCT u) c FROM $from GROUP BY k ORDER BY c DESC;"
  timed_pair
done
