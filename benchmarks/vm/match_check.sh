#!/bin/bash
# Check all groups before timing, including colliding hot and infrequent pairs.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/match/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/match.sha256)
valid=(v47 match-{stride,early,more,clash})
for exe in "${valid[@]}" match-{hit,spill,drop,first,number,low,stale}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; wrong=0
run_match() {
  status=0
  timeout 60 "$tmp/$1" --by s s ne : n "$2" "${files[@]}" >"$tmp/out" || status=$?
}
while read -r shape groups rows digest names <&3; do
  files=()
  for name in $names; do files+=("$tmp/$name.parquet"); done
  printf -v paths "'%s'," "${files[@]}"
  query="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) c FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB GROUP BY 1,2 ORDER BY c DESC;"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $query" >"$tmp/oracle"
  [[ $(wc -l <"$tmp/oracle") == "$groups" ]]
  [[ $(awk -F, '{sum+=$NF} END {print sum}' "$tmp/oracle") == "$rows" ]]
  [[ $(sort "$tmp/oracle" | sha256sum | cut -d' ' -f1) == "$digest" ]]
  for exe in "${valid[@]}"; do
    for sched in '' + '^'; do
      for k in 1 7 64; do
        echo "$shape $exe $sched $k" >&2
        run_match "$exe" "$sched#c$k"
        [[ $status == 0 ]]
        awk -v k="$k" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
        if [[ $k == 64 ]]; then
          [[ $(sort "$tmp/out" | sha256sum | cut -d' ' -f1) == "$digest" ]]
        fi
        ok=$((ok+1))
      done
    done
  done
  for test in hit spill drop first number low stale; do
    case "$shape/$test" in
      repeat/hit|groups/spill|high/spill|front/hit) want=stop ;;
      singleton/hit|skip/hit|blank/hit|repeat/spill|front/spill) want=pass ;;
      repeat/drop|groups/number|high/first|high/low|reload/stale) want=wrong ;;
      *) continue ;;
    esac
    echo "$shape match-$test $want" >&2
    run_match "match-$test" '#c64'
    if [[ $want == stop ]]; then
      [[ $status == 2 && ! -s $tmp/out ]]
      stops=$((stops+1))
    else
      [[ $status == 0 && -s $tmp/out ]]
      if [[ $want == wrong ]]; then
        [[ $(sort "$tmp/out" | sha256sum | cut -d' ' -f1) != "$digest" ]]
        if awk -v k=64 -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"; then
          echo "Invalid result escaped verification for $shape $test" >&2
          exit 1
        fi
        wrong=$((wrong+1))
      else
        [[ $(sort "$tmp/out" | sha256sum | cut -d' ' -f1) == "$digest" ]]
        ok=$((ok+1))
      fi
    fi
  done
  echo "$shape matched $rows occurrences of $groups pairs"
done 3<"$tmp/expected"
((ok==425 && stops==4 && wrong==5))
echo "$ok correct, $stops expected exits, $wrong bad counts detected"
