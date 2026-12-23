# Fixed query definitions, separate from the 18 release queries.
# Only these named cases choose a grouping column. Each engine reads
# the same eight original files in numeric order.
alternate_setup() {
  local key paths from i
  files=()
  for ((i=92;i<=99;++i)); do
    files+=("$ORIGINAL/$i.parquet")
  done
  printf -v paths "'%s'," "${files[@]}"
  from="FROM read_parquet([${paths%,}])"
  rank_field=0
  rank_rows=10
  case "$1" in
    check-os|check-agent)
      key=OS
      if [[ $1 == check-agent ]]; then key=UserAgent; fi
      args=("$key" nn 0 UserID '+#d')
      sql="SELECT $key,count(DISTINCT UserID) n $from WHERE $key IS NOT NULL GROUP BY $key ORDER BY n DESC;"
      rank_field=2
      rank_rows=all ;;
    check-language|check-source)
      key=BrowserLanguage
      if [[ $1 == check-source ]]; then key=UTMSource; fi
      args=(--by "$key" "$key" ne : UserID '+#d')
      sql="SELECT '0x'||hex($key),count(DISTINCT UserID) n $from WHERE $key<>''::BLOB GROUP BY $key ORDER BY n DESC;"
      rank_field=2
      rank_rows=all ;;
    check-visitors)
      args=(--by Title Title ne : UserID '+#d10')
      sql="SELECT '0x'||hex(Title),n FROM (SELECT Title,count(DISTINCT UserID) n $from WHERE Title<>''::BLOB GROUP BY Title ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      rank_field=2 ;;
    check-country|check-minor|check-pages)
      local measure=OS
      key=BrowserCountry
      if [[ $1 == check-minor ]]; then key=UserAgentMinor; fi
      if [[ $1 == check-pages ]]; then key=OriginalURL; measure=SearchEngineID; fi
      args=(--by "$key" "$key" ne : "$measure" '+#c10')
      sql="SELECT coalesce($measure::VARCHAR,'NULL'),'0x'||hex($key),n FROM (SELECT $key,$measure,count(*) n $from WHERE $key<>''::BLOB GROUP BY $key,$measure ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      rank_field=3 ;;
    check-original|check-titles|check-campaign)
      key=OriginalURL
      if [[ $1 == check-titles ]]; then key=Title; fi
      if [[ $1 == check-campaign ]]; then key=UTMCampaign; fi
      args=("$key" ne : % '+@')
      sql="SELECT count(DISTINCT $key) $from WHERE $key<>''::BLOB;" ;;
    check-ip)
      args=(ClientIP nn 0 % '+@')
      sql="SELECT count(DISTINCT ClientIP) $from WHERE ClientIP IS NOT NULL;" ;;
    check-referer)
      args=(Referer contains ':www.' '*' '+@')
      sql="SELECT count(*) FROM read_parquet([${paths%,}],binary_as_string=true) WHERE contains(Referer,'www.');" ;;
    check-prefix)
      args=(OriginalURL starts_with ':https://' '*' '+@')
      sql="SELECT count(*) FROM read_parquet([${paths%,}],binary_as_string=true) WHERE starts_with(OriginalURL,'https://');" ;;
    *) return 2 ;;
  esac
  args+=("${files[@]}")
}
