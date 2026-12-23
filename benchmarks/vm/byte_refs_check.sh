#!/bin/bash
# Validate dictionary references against independent construction and DuckDB.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/byte-refs/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/byte-refs.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 id-refs id-full); fi
for reader in "${readers[@]}" id-{enter,repeat,eight,tail}; do
  cp "/binset/$reader" "$tmp/"
  sha256sum "$tmp/$reader"
done
sha256sum ./duckdb "$tmp/expected"
while read -r name route op mode digest <&3; do
  file=$tmp/$name.parquet
  from="FROM read_parquet('$file') WHERE s IS NOT NULL"
  if [[ $op == ne ]]; then from+=" AND s<>''::BLOB"; fi
  if [[ $mode == d ]]; then
    sql="SELECT '0x'||hex(s),count(DISTINCT n) $from GROUP BY s"
  else
    sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) $from GROUP BY s,n"
  fi
  echo "Checking $name $op $mode" >&2
  ./duckdb -batch -bail -csv -noheader -c "SET threads=2; $sql" | sort >"$tmp/ref"
  [[ $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  cmd=(--by s s "$op" : n)
  if [[ $op == ne && $mode == d ]]; then
    detectors=(id-enter)
    if [[ $name == width* && $route == 1 ]]; then detectors+=(id-repeat id-eight id-tail); fi
    for reader in "${detectors[@]}"; do
      code=0
      timeout 20 "$tmp/$reader" "${cmd[@]}" "#$mode" "$file" | cat >"$tmp/out" || code=$?
      if [[ $route == 1 ]]; then
        [[ $code == 2 && ! -s $tmp/out ]] || { echo "missed $reader $name $code"; exit 1; }
      else
        [[ $code == 0 ]] && sort "$tmp/out" | cmp "$tmp/ref" - || { echo "entered $reader $name $code"; exit 1; }
      fi
    done
  fi
  for sched in '' + '^'; do
    for reader in "${readers[@]}"; do
      echo "$name $reader $sched#$mode" >&2
      timeout 20 "$tmp/$reader" "${cmd[@]}" "$sched#$mode" "$file" | sort | cmp "$tmp/ref" -
    done
  done
  echo "$name $op $mode matched $digest in three schedules"
done 3<"$tmp/expected"
# Bad IDs in either half of a packed block must reject even after a valid
# shard. Test the other execution mode on the same bytes independently.
for bad in "$tmp"/bad-*.parquet; do
  for reader in "${readers[@]}"; do
    for mode in '#d' '+#d' '^#c64'; do
      code=0
      timeout 20 "$tmp/$reader" --by s s ne : n "$mode" "$tmp/width2.parquet" "$bad" | cat >"$tmp/out" || code=$?
      [[ $code == 2 && ! -s $tmp/out ]] || { echo "$reader $bad $mode status $code"; exit 1; }
    done
  done
  echo "${bad##*/} rejected before output"
done
