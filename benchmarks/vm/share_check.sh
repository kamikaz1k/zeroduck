#!/bin/bash
# Check every group and every byte. Seven empty-key shards leave workers idle.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/share/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/share.sha256)
readers=(v47 share-{one,groups,soon,fail})
for exe in "${readers[@]}" share-{start,child,write,drop,loser,stale}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
for i in {1..7}; do
  ln "$tmp/pad.parquet" "$tmp/little-$i.parquet"
  ln "$tmp/required.parquet" "$tmp/req-$i.parquet"
done
ok=0; stops=0; wrong=0
run_share() {
  status=0
  timeout 90 "$tmp/$1" --by k k ne : n "$2$mode" "${files[@]}" >"$tmp/out" || status=$?
}
while read -r shape pairs rows groups composite distinct names <&3; do
  files=()
  for name in $names; do files+=("$tmp/$name.parquet"); done
  if [[ $shape == plain ]]; then files+=("$tmp"/req-*.parquet)
  else files+=("$tmp"/little-*.parquet); fi
  printf -v paths "'%s'," "${files[@]}"
  from="FROM read_parquet([${paths%,}]) WHERE k<>''::BLOB"
  for mode in '#d' '#c64'; do
    if [[ $mode == '#d' ]]; then
      sql="SELECT '0x'||hex(k),count(DISTINCT n) c $from GROUP BY k"
      digest=$distinct; count=$groups; field=2
    else
      sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(k),count(*) c $from GROUP BY k,n"
      digest=$composite; count=$pairs; field=3
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/ref"
    [[ $(sha256sum <"$tmp/ref"|cut -d' ' -f1) == "$digest" && $(wc -l <"$tmp/ref") == "$count" ]]
    if [[ $field == 3 ]]; then [[ $(awk -F, '{n+=$NF} END {print n}' "$tmp/ref") == "$rows" ]]; fi
    for exe in "${readers[@]}"; do
      for sched in '' + '^'; do
        echo "$shape $mode $exe $sched" >&2
        run_share "$exe" "$sched"
        [[ $status == 0 ]]
        sort -s -C -t, -k"$field,${field}nr" "$tmp/out"
        sort "$tmp/out" | cmp - "$tmp/ref"
        ok=$((ok+1))
      done
    done
    for test in start child write drop loser stale; do
      case "$shape/$test" in
        tiny/start|plain/start|plain/child|plain/write|sparse/write|checked/write|first/write|middle/write|last/write|many/write) want=stop ;;
        tiny/child|dict/start|dict/write|v2/start|v2/write|raw/start|raw/write) want=pass ;;
        plain/drop|sparse/drop) [[ $field == 3 ]] || continue; want=wrong ;;
        plain/loser|checked/loser|middle/loser) want=pass ;;
        plain/stale|checked/stale|middle/stale) want=stop ;;
        *) continue ;;
      esac
      for attempt in {1..6}; do
        echo "$shape $mode $test $want attempt $attempt" >&2
        run_share "share-$test" +
        if [[ $status == 2 ]]; then [[ $want == stop && ! -s $tmp/out ]]; break; fi
        [[ $status == 0 && -s $tmp/out ]]
        sort "$tmp/out" >"$tmp/check"
        if ! cmp -s "$tmp/check" "$tmp/ref"; then [[ $want == wrong ]]; break; fi
        [[ $want == pass ]] && break
      done
      case $want in
        stop) [[ $status == 2 ]]; stops=$((stops+1)) ;;
        pass) [[ $status == 0 ]]; cmp "$tmp/check" "$tmp/ref"; ok=$((ok+1)) ;;
        wrong) [[ $status == 0 ]] && ! cmp -s "$tmp/check" "$tmp/ref" || exit 1
               wrong=$((wrong+1)) ;;
      esac
      echo "$shape $mode $test $want on attempt $attempt"
    done
  done
  echo "$shape passed $groups full distinct groups, $pairs pairs and $rows selected rows"
done 3<"$tmp/expected"
files=("$tmp/damaged.parquet" "$tmp"/little-*.parquet)
for exe in "${readers[@]}"; do
  for sched in '' + '^'; do
    for mode in '#d' '#c64'; do
      run_share "$exe" "$sched"
      [[ $status == 2 && ! -s $tmp/out ]]
      stops=$((stops+1))
    done
  done
done
((ok==13*30+20 && stops==56 && wrong==2))
echo "$ok correct, $stops expected exits, $wrong missing contributions detected"
