#!/bin/bash
# Selective ID reads must agree on all signed values, even at page changes.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/measure-ids/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/measure-ids.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 measure-{ids,wide,adjacent,guard}); fi
for reader in "${readers[@]}" measure-{narrow,hit,lookup,packed,jump,same}; do
  cp "/binset/$reader" "$tmp/"
  sha256sum "$tmp/$reader"
done
sha256sum ./duckdb "$tmp/expected"
probe() {
  local reader=$1 want=$2 status=0
  timeout 20 "$tmp/$reader" "${args[@]}" "#$mode" "$file" | cat >"$tmp/out" || status=$?
  if [[ $status != "$want" ]]; then
    echo "$name $op $mode $reader expected $want got $status" >&2
    exit 1
  fi
  if [[ $want == 2 ]]; then
    [[ ! -s $tmp/out ]]
  else
    sort "$tmp/out" | cmp "$tmp/ref" -
  fi
}
validated=0
while read -r name route op mode digest <&3; do
  [[ $name == ${PATTERN:-*} ]] || continue
  file=$tmp/$name.parquet
  args=(--by n n "$op" : s)
  from="FROM read_parquet('$file') WHERE n IS NOT NULL"
  if [[ $op == ne ]]; then from+=" AND n<>''::BLOB"; fi
  if [[ $mode == d ]]; then
    sql="SELECT '0x'||hex(n),count(DISTINCT s) $from GROUP BY n"
  else
    sql="SELECT coalesce(s::VARCHAR,'NULL'),'0x'||hex(n),count(*) $from GROUP BY n,s"
  fi
  echo "Checking $name $op $mode $route" >&2
  ./duckdb -batch -bail -csv -noheader -c "SET threads=2; $sql" | sort >"$tmp/ref"
  [[ $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  if [[ $op == ne ]]; then
    if [[ $route == skip ]]; then
      probe measure-hit 0
    elif [[ $route == rejected ]]; then
      probe measure-lookup 0
    else
      probe measure-hit 2
      probe measure-lookup 2
      if [[ $route == wide ]]; then
        probe measure-narrow 0
        probe measure-packed 2
      else
        probe measure-narrow 2
        probe measure-packed 0
      fi
      if [[ $route == narrow || $route == wide ]]; then
        probe measure-jump 2
      fi
      if [[ $route != mixed ]]; then
        if [[ $mode == d ]]; then probe measure-same 2; else probe measure-same 0; fi
      fi
    fi
  fi
  for sched in '' + '^'; do
    for reader in "${readers[@]}"; do
      echo "$name $reader $sched#$mode" >&2
      timeout 20 "$tmp/$reader" "${args[@]}" "$sched#$mode" "$file" | sort | cmp "$tmp/ref" -
    done
  done
  echo "$name $op $mode matched $digest in three schedules"
  ((validated+=1))
done 3<"$tmp/expected"
((validated>0))
if [[ -n ${PATTERN:-} ]]; then exit 0; fi
((validated==248))
damaged=0
# The first eight rows are all rejected by the byte predicate. Every
# invalid logical ID there must still fail. Only the final padding is free.
for bad in "$tmp"/bad-*.parquet; do
  good=$tmp/${bad##*/bad-}
  good=${good%-w*}-w2.parquet
  [[ -s $good ]]
  for reader in "${readers[@]}"; do
    for mode in '#d' '+#d' '^#c64'; do
      status=0
      timeout 20 "$tmp/$reader" --by n n ne : s "$mode" "$good" "$bad" | cat >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s $tmp/out ]] || { echo "$bad $reader $mode $status" >&2; exit 1; }
    done
  done
  echo "${bad##*/} rejected before output"
  ((damaged+=1))
done
((damaged==606))
