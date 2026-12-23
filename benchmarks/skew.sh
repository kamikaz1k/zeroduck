reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
for threads in 8 1; do
  mode='#1'
  if ((threads==8)); then mode='+#1'; fi
  for dist in spread hot; do
    for sharing in 0 1; do
      name=$dist-$sharing-$threads
      paths=(skew/$dist-$sharing-*.parquet)
      printf -v files "'%s'," "${paths[@]}"
      args=(--by k k ne : '*' "$mode" "${paths[@]}")
      sql="SELECT '0x'||hex(k),count(*) c FROM read_parquet([${files%,}]) WHERE k<>'' GROUP BY k ORDER BY c DESC LIMIT 1;"
      timed_pair
    done
  done
done
