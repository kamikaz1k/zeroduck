# Source from join_trials.sh so the control and the candidate use identical gates.
threads=8
reader=/bench/${DECODE_READER:-table}
sha256sum "$reader" >&2
if [[ ${STAGE:-0} == 1 ]]; then
  cp -R decode /tmp/
  cd /tmp
fi
profile() {
  "$reader" "${args[@]}" >/tmp/ref
  : >/tmp/pcs
  for trial in {1..6}; do
    /bench/profile31 "${args[@]}" >/tmp/result 2>>/tmp/pcs
    cmp /tmp/ref /tmp/result
  done
  od -An -tu8 -w8 -v /tmp/pcs | sort -n | uniq -c | awk -v key="$name" '{print key","$2","$1}'
}
schedule=+
shapes=(spread many URL Title)
if [[ ${SCHEDULE:-files} == groups ]]; then
  schedule='^'
  shapes=(URL Title)
fi
for shape in "${shapes[@]}"; do
  for selectivity in dense sparse; do
    case $shape-$selectivity in
      URL-dense|Title-dense) pred=(eq 0); where='gate=0' ;;
      URL-sparse|Title-sparse) pred=(eq 1); where='gate=1' ;;
      *-dense) pred=(lt 90); where='gate<90' ;;
      *-sparse) pred=(lt 10); where='gate<10' ;;
    esac
    for codec in ${CODECS:-NONE SNAPPY}; do
      paths=(decode/"$shape"-"$codec"-*.parquet)
      printf -v files "'%s'," "${paths[@]}"
      from="FROM read_parquet([${files%,}]) WHERE $where AND k<>''"
      if [[ $job == all ]]; then
        /bench/duckdb -batch -bail -csv -noheader -c "SET threads=8
reader=/bench/${DECODE_READER:-table}
sha256sum "$reader" >&2; SELECT '0x'||hex(k),count(*) $from GROUP BY k;" | sort -S 128M >/tmp/expected
        for grouping in '+#' '^#'; do
          "$reader" --by k --and k ne : gate "${pred[@]}" '*' "$grouping" "${paths[@]}" | sort -S 128M >/tmp/actual
          cmp /tmp/expected /tmp/actual
        done
        hash=$(sha256sum /tmp/actual | cut -d' ' -f1)
        if [[ $codec == NONE ]]; then previous=$hash; else [[ $hash == "$previous" ]]; fi
        echo "$shape-$selectivity-$codec,$(wc -l </tmp/actual),$(awk -F, '{s+=$2} END{print s}' /tmp/actual),$hash"
        continue
      fi
      for op in ${OPERATIONS:-count group}; do
        name=$shape-$selectivity-$codec-$op
        args=(--and k ne : gate "${pred[@]}" '*')
        if [[ $op == count ]]; then
          mode="${schedule}@"
          sql="SELECT count(*) $from;"
        else
          mode="${schedule}#1"
          args=(--by k "${args[@]}")
          sql="SELECT '0x'||hex(k),n FROM (SELECT k,count(*) n $from GROUP BY k ORDER BY n DESC LIMIT 1);"
        fi
        args+=("$mode" "${paths[@]}")
        if [[ $job == profile ]]; then profile; else timed_pair; fi
        echo "$name $(sha256sum /tmp/ref)" >&2
      done
    done
  done
done
