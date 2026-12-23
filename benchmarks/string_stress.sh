reader=/bench/${CLICK_READER:-table}
sha256sum "$reader" >&2
threads=8
mode='+@'
for enc in plain dict; do
  for shape in shared varied; do
    paths=(stress/$shape-$enc-*.parquet)
    printf -v files "'%s'," "${paths[@]}"
    needle=aaaaaaaaaaaaaaaab
    name=contains-$shape-$enc
    args=(s contains ":$needle" '*' "$mode" "${paths[@]}")
    sql="SELECT count(*) FROM read_parquet([${files%,}]) WHERE contains(s,'$needle');"
    timed_pair
  done
  paths=(stress/shared-$enc-*.parquet)
  printf -v files "'%s'," "${paths[@]}"
  printf -v stem '%064d' 0
  stem=${stem//0/a}
  for size in 4 64; do
    for pos in first last; do
      keys=()
      for ((i=1;i<size;i++)); do keys+=("$(printf '%sc%04d' "$stem" "$((i+256))")"); done
      if [[ $pos == first ]]; then keys=("${stem}b0000" "${keys[@]}"); else keys+=("${stem}b0000"); fi
      printf -v list '%s,' "${keys[@]}"
      printf -v sql_list "'%s'," "${keys[@]}"
      args=(s in ":${list%,}" '*' "$mode" "${paths[@]}")
      name=in-$size-$pos-$enc
      sql="SELECT count(*) FROM read_parquet([${files%,}]) WHERE s IN (${sql_list%,});"
      timed_pair
    done
  done
done
