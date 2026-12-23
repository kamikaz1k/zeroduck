#!/bin/bash
# Validate every composite pair and force both local slots and direct updates.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/counter/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/counter.sha256)
readers=(v47 counter-{wide,half,two,clash} "$@")
for exe in "${readers[@]}" counter-{hit,spill,lost}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; wrong=0
run_counter() {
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
  [[ $(awk -F, '{n+=$NF} END {print n}' "$tmp/oracle") == "$rows" ]]
  [[ $(sort "$tmp/oracle" | sha256sum | cut -d' ' -f1) == "$digest" ]]
  for exe in "${readers[@]}"; do
    for schedule in '' + '^'; do
      for k in 1 7 64; do
        echo "$shape $exe $schedule $k" >&2
        run_counter "$exe" "$schedule#c$k"
        [[ $status == 0 ]]
        awk -v k="$k" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
        ok=$((ok+1))
      done
    done
  done
  if [[ $shape == one || $shape == two || $shape == three || $shape == pages ]]; then
    for exe in counter-hit counter-spill counter-lost; do
      run_counter "$exe" '#c64'
      case "$shape/$exe" in
        two/counter-hit|three/counter-hit|three/counter-spill)
          [[ $status == 2 && ! -s $tmp/out ]]
          stops=$((stops+1));;
        two/counter-lost|three/counter-lost)
          [[ $status == 0 && -s $tmp/out ]]
          if awk -v k=64 -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"; then
            echo 'Incorrect second count escaped verification' >&2
            exit 1
          fi
          wrong=$((wrong+1));;
        *)
          [[ $status == 0 ]]
          awk -v k=64 -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
          ok=$((ok+1));;
      esac
    done
  fi
  echo "$shape matched $rows occurrences of $groups pairs"
done 3<"$tmp/expected"
((stops==3 && wrong==2))
echo "$ok exact outputs, $stops controlled exits and $wrong detected missing increments"
