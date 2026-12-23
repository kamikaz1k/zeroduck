#!/bin/bash
# Catch a premature read even when only one source byte is missing.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/sources/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/sources.sha256)
readers=(v47 sources-{order,late,early} "$@")
for exe in "${readers[@]}" sources-{read,wait,wrong}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
matches=0
rejected=0
caught=0
while read -r name dependency digest <&3; do
  file=$tmp/$name.parquet
  ./duckdb -batch -bail -csv -noheader -c "SELECT '0x'||hex(k),count(*) FROM read_parquet('$file') GROUP BY k" >"$tmp/answer"
  [[ $(sha256sum <"$tmp/answer" | cut -d' ' -f1) == "$digest" ]]
  for sched in '' + '^'; do
    for exe in "${readers[@]}" sources-{read,wait,wrong}; do
      echo "$name $exe $sched" >&2
      status=0
      timeout 40 "$tmp/$exe" --by k k ne : '*' "$sched#" "$file" >"$tmp/out" || status=$?
      if [[ ( $exe == sources-read && $dependency == 0 ) || ( $exe == sources-wait && $dependency == 1 ) ]]; then
        [[ $status == 2 && ! -s $tmp/out ]]
        rejected=$((rejected+1))
      elif [[ $exe == sources-wrong && $dependency == 1 ]]; then
        [[ $status == 0 ]]
        if cmp -s "$tmp/out" "$tmp/answer"; then echo "missed dependency $name"; exit 1; fi
        caught=$((caught+1))
      else
        [[ $status == 0 ]]
        cmp "$tmp/out" "$tmp/answer"
        matches=$((matches+1))
      fi
    done
  done
  echo "$name matched $digest"
done 3<"$tmp/expected"
[[ $rejected == 90 && $caught == 30 && $matches == $((90*(${#readers[@]}+3)-rejected-caught)) ]]
echo "$matches matches, $rejected route checks and $caught stale reads detected"
