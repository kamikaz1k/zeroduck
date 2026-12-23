# All workloads use the same per-case arguments for sampling and timing.
source /scripts/runtime_cases.sh
canonicalize_rank() {
  # Only for reports with unspecified order among tied counts. Verify
  # the ranking and all requested key/count pairs. A cutoff tie that changes
  # the membership still fails the comparison.
  if [[ $rank_rows == all ]]; then
    [[ -s $1 ]]
  else
    [[ $(wc -l <"$1") == "$rank_rows" ]]
  fi
  sort -t, -k"$rank_field,${rank_field}nr" -s -C "$1"
  sort -o "$1" "$1"
}
scan_setup() {
  local shape density codec op cmp val where
  rank_field=0
  rank_rows=10
  case "$1" in
    archive-taxi)
      # The compact scalar result predates grouped and extended aggregates.
      # The first two archived readers have only a single-threaded mode.
      files=(taxi/*.parquet)
      [[ ${#files[@]} == 12 ]]
      printf -v paths "'%s'," "${files[@]}"
      args=(PULocationID lt 100 cents)
      case "${BASELINE:-}" in archive-v1|archive-v2) ;; *) args+=(+) ;; esac
      args+=("${files[@]}")
      sql="SELECT count(*),sum(cents),count(cents) FROM read_parquet([${paths%,}]) WHERE PULocationID<100;"
      return ;;
    large-*)
      local chunks task
      IFS=- read -r _ chunks task <<<"$1"
      [[ $chunks =~ ^([1-9]|1[0-9]|2[0-8])$ ]]
      files=(/tmp/holdout/large-keys/chunk-*.parquet)
      [[ ${#files[@]} == 28 ]]
      files=("${files[@]:0:chunks}")
      printf -v paths "'%s'," "${files[@]}"
      local from_sql="FROM read_parquet([${paths%,}]) WHERE k<>''::BLOB"
      if [[ $task == exact ]]; then
        args=(k ne : '%' '+@' "${files[@]}")
        sql="SELECT count(DISTINCT k) $from_sql;"
      else
        [[ $task == group ]]
        args=(--by k k ne : '*' '+#10' "${files[@]}")
        sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n $from_sql GROUP BY k ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      fi
      return ;;
    short-*|equal-*)
      local key task
      if [[ $1 == equal-* ]]; then
        IFS=- read -r _ codec key task <<<"$1"
        [[ $key =~ ^(small|border|medium|longer)$ && $codec =~ ^(none|snappy)$ ]]
        files=(/tmp/holdout/equality/compare-"$codec"-*.parquet)
      else
        IFS=- read -r _ key task <<<"$1"
        [[ $key =~ ^((be|le)([2-9]|1[0-6])|digits|letters|utf8|variable|collisions|single)$ ]]
        files=(/tmp/holdout/short/part-*.parquet)
      fi
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      local from_sql="FROM read_parquet([${paths%,}]) WHERE $key<>''::BLOB"
      if [[ $task == exact ]]; then
        args=("$key" ne : '%' '+@' "${files[@]}")
        sql="SELECT count(DISTINCT $key) $from_sql;"
      else
        [[ $task == group ]]
        args=(--by "$key" "$key" ne : '*' '+#1' "${files[@]}")
        sql="SELECT '0x'||hex($key),n FROM (SELECT $key,count(*) n $from_sql GROUP BY 1 ORDER BY n DESC LIMIT 1);"
      fi
      return ;;
    degree-single|degree-paired|degree-unique|degree-common)
      files=(/tmp/holdout/degree/"${1#degree-}"-*.parquet)
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      rank_field=2
      args=(--by s s starts_with : u "+#d$rank_rows" "${files[@]}")
      sql="SELECT '0x'||hex(s),count(DISTINCT u) AS n FROM read_parquet([${paths%,}]) WHERE s IS NOT NULL GROUP BY s ORDER BY n DESC LIMIT $rank_rows;"
      return ;;
    distinct-one|distinct-sparse|distinct-hot|distinct-wide)
      files=(/tmp/holdout/fanout/"${1#distinct-}"-*.parquet)
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      rank_field=2
      # Ties span the tenth position for these two small group sets.
      # Compare every group and require descending counts in both outputs.
      case $1 in distinct-hot) rank_rows=244 ;; distinct-wide) rank_rows=38 ;; esac
      args=(--by s s ne : u "+#d$rank_rows" "${files[@]}")
      sql="SELECT '0x'||hex(s),cnt FROM (SELECT s,count(DISTINCT u) cnt FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB GROUP BY 1 ORDER BY cnt DESC LIMIT $rank_rows) ORDER BY cnt DESC;"
      return ;;
    composite-one|composite-wide|composite-hot|composite-sparse|mix-dense|mix-low|mix-high|mix-both|mix-many|mix-long)
      if [[ $1 == mix-* ]]; then
        files=(/tmp/holdout/mix-holdout/"${1#mix-}"-*.parquet)
      else
        files=(/tmp/holdout/fanout/"${1#composite-}"-*.parquet)
      fi
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      rank_field=3
      args=(--by s s ne : n '+#c10' "${files[@]}")
      sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),cnt FROM (SELECT n,s,count(*) cnt FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB GROUP BY 1,2 ORDER BY cnt DESC LIMIT 10) ORDER BY cnt DESC;"
      return ;;
    pairs-runs|pairs-shuffled|pairs-taxi|pairs-quantity|pairs-regions|pairs-engine|pairs-counter|pairs-refresh)
      local key measure index
      case "$1" in
        pairs-runs|pairs-shuffled)
          files=(/tmp/holdout/reuse/"${1#pairs-}"-*.parquet)
          [[ ${#files[@]} == 8 ]]
          key=k; measure=u ;;
        pairs-taxi) files=(taxi/*.parquet); key=PULocationID; measure=cents ;;
        pairs-quantity) files=(/tmp/holdout/balanced/*.parquet); key=quantity; measure=cents ;;
        pairs-regions) files=(/tmp/holdout/hits_narrow/*.parquet); key=RegionID; measure=width_px ;;
        *)
          files=()
          for ((index=0;index<8;index++)); do files+=("$ORIGINAL/$index.parquet"); done
          measure=UserID
          case "$1" in
            pairs-engine) key=SearchEngineID ;;
            pairs-counter) key=CounterID ;;
            pairs-refresh) key=IsRefresh ;;
          esac ;;
      esac
      rank_field=2
      rank_rows=all
      printf -v paths "'%s'," "${files[@]}"
      args=("$key" nn 0 "$measure" '+#d' "${files[@]}")
      sql="SELECT $key,count(DISTINCT $measure) n FROM read_parquet([${paths%,}]) WHERE $key IS NOT NULL GROUP BY 1 ORDER BY n DESC;"
      return ;;
    common-*)
      local enc pos size stem i list quoted value
      local -a keys
      IFS=- read -r _ enc pos size <<<"$1"
      [[ $enc == plain || $enc == dict ]]
      [[ $size == 2 || $size == 4 || $size == 64 || $size == 256 ]]
      files=(/tmp/holdout/stress/shared-"$enc"-*.parquet)
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      printf -v stem '%064d' 0
      stem=${stem//0/a}
      keys=()
      for ((i=1;i<size;i++)); do
        if [[ $pos == dense ]]; then
          printf -v value '%sc%04d' "$stem" "$i"
        else
          printf -v value '%sc%04d' "$stem" "$((256+i))"
        fi
        keys+=("$value")
      done
      case "$pos" in
        first) keys=("${stem}b0000" "${keys[@]}") ;;
        last|dense) keys+=("${stem}b0000") ;;
        *) return 2 ;;
      esac
      printf -v list '%s,' "${keys[@]}"
      printf -v quoted "'%s'," "${keys[@]}"
      args=(s in ":${list%,}" '*' '+@' "${files[@]}")
      sql="SELECT count(*) FROM read_parquet([${paths%,}]) WHERE s IN (${quoted%,});"
      return ;;
    report-*|members-*)
      # Guardrails outside the fixed score. Use the same literals and
      # source order at both scales. Literal selection is never timed.
      local family variant count index key from_sql list quoted
      IFS=- read -r family variant count <<<"$1"
      [[ $count == 8 || $count == 100 ]]
      files=()
      for ((index=0;index<count;index++)); do files+=("$ORIGINAL/$index.parquet"); done
      printf -v paths "'%s'," "${files[@]}"
      from_sql="FROM read_parquet([${paths%,}],binary_as_string=true)"
      if [[ $family == members ]]; then
        case "$variant" in
          models)
            args=(MobilePhoneModel in :iPad,iPhone '*' '+@')
            sql="SELECT count(*) $from_sql WHERE MobilePhoneModel IN ('iPad','iPhone');" ;;
          2|8|64|512|4096)
            if [[ -z ${term_sample_ready:-} ]]; then
              local sample
              printf -v sample "'%s'," "${files[@]:0:8}"
              # Include Cyrillic words. At most 30 bytes per member
              # plus a comma stays inside Linux's 128 KiB argv limit.
              mapfile -t sampled_terms < <(./duckdb -batch -bail -noheader -list -c "SET threads=8; SELECT SearchPhrase FROM read_parquet([${sample%,}],binary_as_string=true) WHERE regexp_full_match(SearchPhrase,'[A-Za-z0-9А-Яа-яЁё._-]{2,15}') GROUP BY 1 ORDER BY count(*) DESC,1 LIMIT 4096;")
              [[ ${#sampled_terms[@]} == 4096 ]]
              term_sample_ready=1
            fi
            printf -v list '%s,' "${sampled_terms[@]:0:variant}"
            printf -v quoted "'%s'," "${sampled_terms[@]:0:variant}"
            args=(SearchPhrase in ":${list%,}" '*' '+@')
            sql="SELECT count(*) $from_sql WHERE SearchPhrase IN (${quoted%,});" ;;
          *) return 2 ;;
        esac
      else
        rank_field=2
        case "$variant" in
          Q9)
            args=(RegionID nn 0 UserID '+#d10')
            sql="SELECT RegionID,count(DISTINCT UserID) n $from_sql GROUP BY 1 ORDER BY n DESC LIMIT 10;" ;;
          Q11|Q14)
            key=SearchPhrase
            if [[ $variant == Q11 ]]; then key=MobilePhoneModel; fi
            args=(--by "$key" "$key" ne : UserID '+#d10')
            sql="SELECT '0x'||hex($key),n FROM (SELECT $key,count(DISTINCT UserID) n $from_sql WHERE $key<>'' GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;" ;;
          Q15)
            rank_field=3
            args=(--by SearchPhrase SearchPhrase ne : SearchEngineID '+#c10')
            sql="SELECT SearchEngineID,'0x'||hex(SearchPhrase),n FROM (SELECT SearchEngineID,SearchPhrase,count(*) n $from_sql WHERE SearchPhrase<>'' GROUP BY 1,2 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;" ;;
          *) return 2 ;;
        esac
      fi
      args+=("${files[@]}")
      return ;;
    subset-*)
      # Replay an unchanged query on a prefix of its file list. Keep the
      # reader argv and SQL input list in lockstep, including repeated paths.
      local rest=${1#subset-} n item original length
      n=${rest%%-*}
      item=${rest#*-}
      [[ $n =~ ^[1-9][0-9]?$ && $item != subset-* ]]
      scan_setup "$item"
      (( n <= ${#files[@]} ))
      length=$((${#args[@]}-${#files[@]}))
      [[ ${args[length]} == "${files[0]}" ]]
      printf -v original "'%s'," "${files[@]}"
      original="[${original%,}]"
      [[ $sql == *"$original"* ]]
      files=("${files[@]:0:n}")
      args=("${args[@]:0:length}" "${files[@]}")
      printf -v paths "'%s'," "${files[@]}"
      sql=${sql/"$original"/"[${paths%,}]"}
      return ;;
    bin-*)
      local sets=/tmp/holdout/partition-sets i
      case "$1" in
        bin-skew-*)
          local n=${1##*-}
          files=()
          for ((i=0;i<n;i++)); do files+=("$sets/bin-skew.parquet"); done ;;
        bin-same-*|bin-fill)
          local n=${1#bin-same-}
          if [[ $1 == bin-fill ]]; then n=32; fi
          files=()
          for ((i=0;i<n;i++)); do files+=("$sets/bin-same.parquet"); done
          if [[ $1 != bin-fill ]]; then files+=("$sets/bin-edge.parquet"); fi ;;
        bin-mixed) files=("$sets"/bin-scatter*.parquet "$sets"/bin-plain*.parquet) ;;
        *) files=("$sets/$1"*.parquet) ;;
      esac
      printf -v paths "'%s'," "${files[@]}"
      args=(k nn 0 % '+@' "${files[@]}")
      sql="SELECT count(DISTINCT k) FROM read_parquet([${paths%,}]);"
      return ;;
    self-*)
      local op
      IFS=- read -r _ shape op <<<"$1"
      case "$shape" in
        spread|many) files=(decode/"$shape"-NONE-*.parquet) ;;
        hot|dict) files=(/tmp/holdout/filtered/"$shape"-*.parquet) ;;
        *) return 2 ;;
      esac
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}]) WHERE k<>''"
      if [[ $op == exact ]]; then
        args=(k ne : '%' '+@' "${files[@]}")
        sql="SELECT count(DISTINCT k) $from;"
      else
        args=(--by k k ne : '*' '+#1' "${files[@]}")
        sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n $from GROUP BY 1 ORDER BY n DESC LIMIT 1);"
      fi
      return ;;
    exact-*|rank-*|adaptive-*)
      local operation key count i
      IFS=- read -r operation key count <<<"$1"
      case "$key" in SearchPhrase|URL|Title|Referer|MobilePhoneModel) ;; *) return 2 ;; esac
      [[ $count =~ ^[1-9][0-9]?$|^100$ ]]
      files=()
      for ((i=0;i<count;i++)); do files+=("$ORIGINAL/$i.parquet"); done
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}]) WHERE $key<>''"
      if [[ $operation == exact ]]; then
        args=("$key" ne : '%' '+@' "${files[@]}")
        sql="SELECT count(DISTINCT $key) $from;"
      else
        local measure='*'
        if [[ $operation == adaptive ]]; then measure='*a'; fi
        args=(--by "$key" "$key" ne : "$measure" '+#10' "${files[@]}")
        sql="SELECT '0x'||hex($key),n FROM (SELECT $key,count(*) n $from GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      fi
      return ;;
    range-*)
      local key i
      IFS=- read -r shape key op val <<<"$1"
      case "$key" in SearchPhrase|URL|Title|Referer|MobilePhoneModel) ;; *) return 2 ;; esac
      case "$op" in
        eq) cmp='=' ;; ne) cmp='<>' ;; gt) cmp='>' ;; ge) cmp='>=' ;;
        lt) cmp='<' ;; le) cmp='<=' ;; starts_with) cmp='' ;; *) return 2 ;;
      esac
      [[ $val != *"'"* ]]
      files=()
      for ((i=0;i<8;i++)); do files+=("$ORIGINAL/$i.parquet"); done
      printf -v paths "'%s'," "${files[@]}"
      where="$key $cmp '$val'"
      if [[ $op == starts_with ]]; then where="starts_with($key,'$val')"; fi
      args=("$key" "$op" ":$val" '*' '+@' "${files[@]}")
      sql="SELECT count(*) FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $where;"
      return ;;
    google8|google25|google50|google75|urlraw8|urlraw100|titleraw8|titleraw100)
      local count=${1//[!0-9]/} key=URL i
      files=()
      for ((i=0;i<count;i++)); do files+=("$ORIGINAL/$i.parquet"); done
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}],binary_as_string=true)"
      if [[ $1 == google* ]]; then
        args=(URL contains :google '*' '+@')
        sql="SELECT count(*) $from WHERE URL LIKE '%google%';"
      else
        if [[ $1 == title* ]]; then key=Title; fi
        args=("$key" ne : '*' '+@')
        sql="SELECT count(*) $from WHERE $key<>'';"
      fi
      args+=("${files[@]}")
      return ;;
    users1|users4|users8|users16|users32|users64|distinct-day|distinct-region|distinct-counter|distinct-quantity|distinct-discount|distinct-pickup|distinct-model|distinct-width)
      local key
      files=("$ORIGINAL"/*.parquet)
      case "$1" in
        users*) key=UserID
          local count=${1#users} i
          files=()
          for ((i=0;i<count;i++)); do files+=("$ORIGINAL/$i.parquet"); done ;;
        distinct-day) key=EventDate ;;
        distinct-region) key=RegionID ;;
        distinct-counter) key=CounterID ;;
        distinct-quantity) key=quantity; files=(/tmp/holdout/balanced/*.parquet) ;;
        distinct-discount) key=discount; files=(/tmp/holdout/balanced/*.parquet) ;;
        distinct-pickup) key=PULocationID; files=(taxi/*.parquet) ;;
        distinct-width) key=width_px; files=(/tmp/holdout/hits_narrow/*.parquet) ;;
        distinct-model) key=MobilePhoneModel; files=(/tmp/holdout/projected-snappy/[0-7].parquet) ;;
      esac
      printf -v paths "'%s'," "${files[@]}"
      args=("$key" nn 0 % '+@' "${files[@]}")
      if [[ $1 == distinct-model ]]; then args=("$key" starts_with : % '+@' "${files[@]}"); fi
      sql="SELECT count(DISTINCT $key) FROM read_parquet([${paths%,}]);"
      return ;;
    search-*)
      local key target
      IFS=- read -r _ key target <<<"$1"
      case "$key" in alternating|labels|short) ;; *) return 1 ;; esac
      files=(/tmp/holdout/substrings/"$key"-*.parquet)
      [[ ${#files[@]} == 8 && -f ${files[0]} ]]
      case "$target" in
        abac|abababac|baa|aac|cba|pending|state|done|あい|просмотр|réussi) ;;
        aaa|aaaaa|aaab|abaaab|bbb|aca|abaaaaac|penXing|peNdXng|ndind|abababa|ababab|dang) ;;
        *) return 1 ;;
      esac
      printf -v paths "'%s'," "${files[@]}"
      args=(s contains ":$target" '*' '+@' "${files[@]}")
      sql="SELECT count(*) FROM read_parquet([${paths%,}]) WHERE contains(s,'$target');"
      return ;;
    find-*)
      local key target
      files=(/tmp/holdout/projected-snappy/[0-7].parquet)
      [[ ${#files[@]} == 8 ]]
      key=URL
      case "$1" in
        find-url) target=google ;;
        find-byte) target=/ ;;
        find-pair) target=oo ;;
        find-common) target=http ;;
        find-rare) target=notlikelyinthepage ;;
        find-encoded) target='%D0' ;;
        find-title) key=Title; target=the ;;
        find-utf8) key=Title; target=Яндекс ;;
        *) return 1 ;;
      esac
      printf -v paths "'%s'," "${files[@]}"
      args=("$key" contains ":$target" '*' '+@' "${files[@]}")
      sql="SELECT count(*) FROM read_parquet([${paths%,}],binary_as_string=true) WHERE contains($key,'$target');"
      return ;;
    taxi-id-*|quantity-id-*|refresh-id-*|region-id-*|day-id-*)
      local key limit
      case $1 in
        taxi-*) files=(taxi/*.parquet); key=PULocationID; limit=100 ;;
        quantity-*) files=(/tmp/holdout/balanced/*.parquet); key=quantity; limit=25 ;;
        refresh-*) files=("$ORIGINAL"/*.parquet); key=IsRefresh; limit=1 ;;
        day-*) files=("$ORIGINAL"/*.parquet); key=EventDate; limit=15905 ;;
        region-*) files=(/tmp/holdout/hits_narrow/*.parquet); key=RegionID; limit=100 ;;
      esac
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}]) WHERE $key<$limit"
      if [[ $1 == *-group ]]; then
        args=("$key" lt "$limit" '*' '+#' "${files[@]}")
        sql="SELECT $key,count(*) $from GROUP BY 1 ORDER BY count(*) DESC,1;"
      else
        args=("$key" lt "$limit" '*' '+@' "${files[@]}")
        sql="SELECT count(*) $from;"
      fi
      return ;;
    adcount|adgroups|users100|top100|google100)
      files=("$ORIGINAL"/*.parquet)
      [[ ${#files[@]} == 100 ]]
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}])"
      case "$1" in
        adcount) args=(AdvEngineID ne 0 '*' '+@')
          sql="SELECT count(*) $from WHERE AdvEngineID<>0;" ;;
        adgroups) args=(AdvEngineID ne 0 '*' '+#')
          sql="SELECT AdvEngineID,count(*) $from WHERE AdvEngineID<>0 GROUP BY 1 ORDER BY count(*) DESC,1;" ;;
        users100) args=(UserID nn 0 % '+@')
          sql="SELECT count(DISTINCT UserID) $from;" ;;
        top100) args=(--by SearchPhrase SearchPhrase ne : '*' '+#10')
          sql="SELECT '0x'||hex(SearchPhrase),n FROM (SELECT SearchPhrase,count(*) n $from WHERE SearchPhrase<>'' GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;" ;;
        google100) args=(URL contains :google '*' '+@')
          sql="SELECT count(*) FROM read_parquet([${paths%,}],binary_as_string=true) WHERE URL LIKE '%google%';" ;;
      esac
      args+=("${files[@]}")
      return ;;
    original*|Q37|Q38|taxi|url|title|raw) setup "$1" 8; return ;;
    phrases8|phrases100|top8|models8)
      files=("$ORIGINAL"/[0-7].parquet)
      if [[ $1 == phrases100 ]]; then files=("$ORIGINAL"/*.parquet); fi
      if [[ $1 == phrases100 ]]; then [[ ${#files[@]} == 100 ]]; else [[ ${#files[@]} == 8 ]]; fi
      printf -v paths "'%s'," "${files[@]}"
      from="FROM read_parquet([${paths%,}])"
      if [[ $1 == phrases* ]]; then
        args=(SearchPhrase starts_with : % '+@' "${files[@]}")
        sql="SELECT count(DISTINCT SearchPhrase) $from;"
      else
        local key=SearchPhrase
        if [[ $1 == models8 ]]; then key=MobilePhoneModel; fi
        args=(--by "$key" "$key" ne : '*' '+#10' "${files[@]}")
        sql="SELECT '0x'||hex($key),n FROM (SELECT $key,count(*) n $from WHERE $key<>'' GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC;"
      fi
      return ;;
    regions|lineitem|regions-low|regions-high|lineitem-low|lineitem-high|taxi-low|taxi-high)
      local key measure limit
      if [[ $1 == regions* ]]; then
        key=RegionID; measure=width_px; limit=100; files=(/tmp/holdout/hits_narrow/*.parquet)
        if [[ $1 == *-low ]]; then limit=1; elif [[ $1 == *-high ]]; then limit=50000; fi
      elif [[ $1 == taxi-* ]]; then
        key=PULocationID; measure=cents; files=(taxi/*.parquet)
        if [[ $1 == *-low ]]; then limit=5; else limit=266; fi
      else
        key=quantity; measure=cents; limit=25; files=(/tmp/holdout/balanced/*.parquet)
        if [[ $1 == *-low ]]; then limit=2; elif [[ $1 == *-high ]]; then limit=50; fi
      fi
      printf -v paths "'%s'," "${files[@]}"
      args=("$key" lt "$limit" "$measure" '+@' "${files[@]}")
      sql="SELECT count(*),sum($measure),count($measure),min($measure),max($measure),sum($measure)::VARCHAR||'/'||count($measure)::VARCHAR FROM read_parquet([${paths%,}]) WHERE $key<$limit;"
      return ;;
    Title|URL|MobilePhoneModel)
      files=(/tmp/holdout/projected-snappy/[0-7].parquet)
      [[ ${#files[@]} == 8 ]]
      printf -v paths "'%s'," "${files[@]}"
      args=("$1" ne : '*' '+@' "${files[@]}")
      sql="SELECT count(*) FROM read_parquet([${paths%,}]) WHERE $1<>'';"
      return ;;
  esac
  IFS=- read -r shape density codec op <<<"$1"
  name=$1
  files=(decode/"$shape"-"$codec"-*.parquet)
  if [[ $shape == URL || $shape == Title ]]; then
    [[ ${#files[@]} == 4 ]]
    cmp=eq; val=0; if [[ $density == sparse ]]; then val=1; fi
    where="gate=$val"; prefix='^'
  else
    [[ ${#files[@]} == 8 ]]
    cmp=lt; val=90; if [[ $density == sparse ]]; then val=10; fi
    where="gate<$val"; prefix='+'
  fi
  printf -v paths "'%s'," "${files[@]}"
  from="FROM read_parquet([${paths%,}]) WHERE $where AND k<>''"
  if [[ $op == group ]]; then
    args=(--by k --and k ne : gate "$cmp" "$val" '*' "${prefix}#1" "${files[@]}")
    sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n $from GROUP BY k ORDER BY n DESC LIMIT 1);"
  else
    args=(--and k ne : gate "$cmp" "$val" '*' "${prefix}@" "${files[@]}")
    sql="SELECT count(*) $from;"
  fi
}
scan_cases=(original37 original38 Q37 Q38 {URL,Title,many,spread}-{dense,sparse}-{NONE,SNAPPY}-{group,count} taxi)
