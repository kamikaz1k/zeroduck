#!/bin/bash
# An unsuccessful slot publication must never appear in output.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/publish/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/publish.sha256)
readers=(v47 publish-{first,sign,dense,lost,retry} "$@")
for exe in "${readers[@]}" publish-{missing,forced,ghost,seen}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
matches=0
rejects=0
run_publication() {
  local reader=$1
  shift
  status=0
  timeout 25 "$tmp/$reader" "$@" >"$tmp/out" || status=$?
}
check_hit() {
  if [[ $status != 2 || -s $tmp/out ]]; then
    echo "missing witness $shape $op $sched $1 $status" >&2
    exit 1
  fi
  rejects=$((rejects+1))
}
while read -r shape op count digest names <&3; do
  files=()
  for k in $names; do files+=("$tmp/$k.parquet"); done
  printf -v paths "'%s'," "${files[@]}"
  from="FROM read_parquet([${paths%,}]) WHERE s IS NOT NULL"
  if [[ $op == ne ]]; then from+=" AND s<>''::BLOB"; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(s),count(*) n $from GROUP BY s ORDER BY n DESC;" >"$tmp/oracle"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT count(DISTINCT s) $from;" >"$tmp/scalar"
  [[ $(sort "$tmp/oracle" | sha256sum | cut -d' ' -f1) == "$digest" && $(cat "$tmp/scalar") == "$count" ]]
  for sched in '' + '^'; do
    for exe in "${readers[@]}"; do
      echo "$shape $op $exe $sched" >&2
      run_publication "$exe" s "$op" : % "$sched@" "${files[@]}"
      [[ $status == 0 ]]
      cmp "$tmp/scalar" "$tmp/out"
      for k in '' 1 7; do
        run_publication "$exe" --by s s "$op" : '*' "$sched#$k" "${files[@]}"
        [[ $status == 0 ]]
        awk -v k="${k:-$count}" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
      done
      matches=$((matches+4))
    done
    if [[ $shape == new || $shape == only ]]; then
      for exe in publish-{missing,forced,seen}; do
        run_publication "$exe" s "$op" : % "$sched@" "${files[@]}"
        if [[ $shape == new ]]; then
          check_hit "$exe"
        else
          [[ $status == 0 ]]
          cmp "$tmp/scalar" "$tmp/out"
          matches=$((matches+1))
        fi
      done
      if [[ $shape == new && $op == ne ]]; then
        run_publication publish-ghost --by s s ne : '*' "$sched#" "${files[@]}"
        [[ $status == 0 ]]
        if awk -v k="$count" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"; then
          echo 'Leaked reservation went undetected' >&2
          exit 1
        fi
        rejects=$((rejects+1))
      fi
    fi
  done
  echo "$shape $op matched $count keys $digest"
done 3<"$tmp/expected"
echo "$matches exact results and $rejects rejection or mismatch witnesses"
