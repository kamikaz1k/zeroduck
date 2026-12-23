reader=/bench/byte-last
sha256sum "$reader" >&2
/bench/duckdb --version >&2
for threads in 8 1; do
  mode=@
  if ((threads==8)); then mode=+@; fi
  for shape in runs shuffle; do
    files=(byte-reuse/"$shape"-*.parquet)
    printf -v paths "'%s'," "${files[@]}"
    name="$shape-$threads"
    args=(s starts_with : % "$mode" "${files[@]}")
    sql="SELECT count(DISTINCT s) FROM read_parquet([${paths%,}]);"
    timed_pair
  done
done
