# Count byte keys across several cardinalities on the same eight shards.
reader=/bench/table
paths=(hits/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
threads=8
mode='+#10'
for col in URL Title Referer SearchPhrase; do
  name="$col-8m-8"
  pred=(starts_with :)
  where=true
  if [[ $col == SearchPhrase ]]; then pred=(ne :); where="SearchPhrase<>''"; fi
  args=(--by "$col" "$col" "${pred[@]}" '*a' "$mode" "${paths[@]}")
  sql="SELECT '0x'||hex($col),c FROM (SELECT $col,count(*) AS c FROM read_parquet([${files%,}]) WHERE $where GROUP BY $col ORDER BY c DESC LIMIT 10) ORDER BY c DESC;"
  timed_pair
done
