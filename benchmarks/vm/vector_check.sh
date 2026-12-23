#!/bin/bash
# Validate exact answers and every long-key hash separately from speed.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
family=${FAMILY:-vector}
[[ $family == twin || $family == vector ]]
cp /inputs/"$family"/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet "/inputs/$family.sha256")
for exe in v47 "$family"-{full,wide,long,hit,trace,wrong}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
matched=0; failed=0; caught=0; traced=0
while read -r label n pairs <&3; do
  file="$tmp/$label.parquet"
  ./duckdb -batch -bail -noheader -csv -c "SELECT count(DISTINCT s) FROM read_parquet('$file') WHERE s<>''::BLOB" >"$tmp/ref"
  printf '%s\n' "$n" | cmp - "$tmp/ref"
  for mode in trace wrong; do
    timeout 50 "$tmp/$family-$mode" s ne : % @ "$file" >"$tmp/out" 2>"$tmp/trace"
    cmp "$tmp/out" "$tmp/ref"
    [[ $(wc -c <"$tmp/trace") == $((16*pairs)) ]]
    if [[ $mode == wrong && $pairs != 0 ]]; then
      if cmp -s "$tmp/trace" "$tmp/$label.pairs"; then exit 1; fi
      caught=$((caught+1))
    else
      cmp "$tmp/trace" "$tmp/$label.pairs"
      traced=$((traced+pairs))
    fi
    matched=$((matched+1))
  done
  files=()
  for i in {1..8}; do
    ln "$file" "$tmp/$label-$i.parquet"
    files+=("$tmp/$label-$i.parquet")
  done
  for exe in v47 "$family"-{full,wide,long,hit}; do
    for sched in '' + '^'; do
      for passes in % %4; do
        status=0
        timeout 90 "$tmp/$exe" s ne : "$passes" "$sched@" "${files[@]}" >"$tmp/out" || status=$?
        if [[ $exe == "$family-hit" && $pairs != 0 ]]; then
          [[ $status == 2 && ! -s $tmp/out ]]
          failed=$((failed+1))
        else
          [[ $status == 0 ]]
          cmp "$tmp/out" "$tmp/ref"
          matched=$((matched+1))
        fi
      done
    done
  done
  echo "$label $pairs hashes $n distinct"
done 3<"$tmp/expected"
[[ $caught == 5 && $failed == 30 && $matched == 194 && $traced -gt 16000 ]]
echo "$matched exact answers, $failed expected exits, $traced hashes verified, $caught wrong traces detected"
