# Called after scan_cases.sh. Keep old, checksummed timings reproducible.
dictionary_setup() {
  local shape op from_sql
  IFS=- read -r _ shape op <<<"$1"
  [[ $shape =~ ^(one|pages|runs|sparse|medium|many|limit|over|nulls|chunks|alternating)$ ]]
  files=(/tmp/holdout/dictionaries/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  printf -v paths "'%s'," "${files[@]}"
  from_sql="FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB"
  rank_field=2
  rank_rows=10
  args=(--by s s ne : n)
  case "$op" in
    all)
      rank_rows=all
      args+=('+#d')
      sql="SELECT '0x'||hex(s),count(DISTINCT n) $from_sql GROUP BY s ORDER BY 2 DESC;" ;;
    d)
      args+=('+#d10')
      sql="SELECT '0x'||hex(s),count(DISTINCT n) $from_sql GROUP BY s ORDER BY 2 DESC LIMIT 10;" ;;
    c)
      rank_field=3
      args+=('+#c10')
      sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) $from_sql GROUP BY s,n ORDER BY 3 DESC LIMIT 10;" ;;
    *) return 2 ;;
  esac
  args+=("${files[@]}")
}
