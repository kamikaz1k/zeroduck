threads=8
mode='+@'
for writer in arrow duck; do
  for layout in normal reordered; do
    name=$writer-$layout
    paths=(writer/"$name"-*.parquet)
    [[ ${#paths[@]} == 8 ]]
    printf -v files "'%s'," "${paths[@]}"
    args=(--and s ne : k ge 3 '*' "$mode" "${paths[@]}")
    sql="SELECT count(*) FROM read_parquet([${files%,}]) WHERE s<>'' AND k>=3;"
    timed_pair
    cat /tmp/ref >&2
  done
done
