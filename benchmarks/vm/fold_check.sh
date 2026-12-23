#!/bin/bash
# Verify the routing cutoff, full groups, scalar counts, and partition replay.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/fold_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(v47 fold-{branch,long,wide})
if (( $# )); then
  [[ $# == 3 ]]
  readers=(v47 "$@")
fi
for exe in "${readers[@]}" fold-hit; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
checks=0
misses=0
for width in 1 2 3 7 8 14 15 16 17 31 32 33 128; do
  status=0
  timeout 60 "$tmp/fold-hit" s ne : '%' @ "$fold_root/width-$width.parquet" >"$tmp/out" || status=$?
  if ((width<16)); then
    [[ $status == 0 ]]
    printf '1\n' | cmp - "$tmp/out"
    misses=$((misses+1))
  else
    [[ $status == 2 && ! -s $tmp/out ]]
    checks=$((checks+1))
  fi
done
[[ $checks == 6 && $misses == 7 ]]
echo "$misses short controls and $checks long detectors"
groups=0
counts=0
while read -r key n digest <&3; do
  fold_setup "structured-$key"
  [[ $n == 65536 ]]
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex($key),count(*)
      FROM read_parquet('$fold_root/keys-*.parquet') WHERE $key<>''::BLOB GROUP BY 1" |
      sort >"$tmp/ref"
  [[ $(wc -l <"$tmp/ref") == "$n" && $(sha256sum <"$tmp/ref"|cut -d' ' -f1) == "$digest" ]]
  for exe in "${readers[@]}"; do
    for sched in '' + '^'; do
      echo "$key $sched $exe" >&2
      timeout 90 "$tmp/$exe" --by "$key" "$key" ne : '*' "$sched#" "${files[@]}" |
        sort >"$tmp/out"
      cmp "$tmp/ref" "$tmp/out"
      groups=$((groups+1))
      for query in '%' '%4'; do
        timeout 90 "$tmp/$exe" "$key" ne : "$query" "$sched@" "${files[@]}" >"$tmp/out"
        printf '%s\n' "$n" | cmp - "$tmp/out"
        counts=$((counts+1))
      done
    done
  done
  echo "$key $digest $n complete groups"
done 3<"$fold_root/expected"
[[ $groups == 72 && $counts == 144 ]]
echo "$groups complete group sets and $counts distinct counts"
