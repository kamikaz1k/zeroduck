#!/bin/bash
# In-place integer IDs, including ignored padding and repeated blocks.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/integer-ids/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/integer-ids.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 integer-plane integer-batch integer-half); fi
for reader in "${readers[@]}" integer-{enter,burst}; do
  cp "/binset/$reader" "$tmp/"
  sha256sum "$tmp/$reader"
done
sha256sum ./duckdb "$tmp/expected"
while read -r name eligible digest <&3; do
  file=$tmp/$name.parquet
  echo "DuckDB $name" >&2
  ./duckdb -batch -bail -csv -noheader -c "SET threads=2; SELECT s,count(DISTINCT n)
    FROM read_parquet('$file') WHERE s IS NOT NULL GROUP BY 1;" | sort >"$tmp/ref"
  [[ $(sha256sum <"$tmp/ref" | cut -c1-64) == "$digest" ]]
  for sched in '' + '^'; do
    for reader in "${readers[@]}" integer-enter integer-burst; do
      echo "$reader $name $sched" >&2
      code=0
      timeout 25 "$tmp/$reader" s nn 0 n "$sched#d" "$file" >"$tmp/out" || code=$?
      if [[ $eligible == 1 && ( $reader == integer-enter || $reader == integer-burst ) ]]; then
        [[ $code == 2 && ! -s $tmp/out ]] || { echo "$name $reader did not enter, status=$code"; exit 1; }
      else
        [[ $code == 0 ]] || { echo "$name $reader failed, status=$code"; exit 1; }
        sort -s -C -t, -k2,2nr "$tmp/out"
        sort "$tmp/out" | cmp "$tmp/ref" -
      fi
    done
  done
  echo "$name matched three schedules, direct=$eligible $digest"
done 3<"$tmp/expected"
for bad in "$tmp"/bad-*.parquet; do
  good=$tmp/${bad##*/bad-}
  good=${good%%-w*}-w2.parquet
  [[ -s $good ]]
  for reader in "${readers[@]}"; do
    for sched in '' + '^'; do
      code=0
      timeout 25 "$tmp/$reader" s nn 0 n "$sched#d" "$good" "$bad" >"$tmp/out" || code=$?
      [[ $code == 2 && ! -s $tmp/out ]] || { echo "$bad $reader $sched status=$code"; exit 1; }
    done
  done
  echo "${bad##*/} rejected without output"
done
