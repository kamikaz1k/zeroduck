#!/bin/bash
# Exercise both presence claims, the admission limit and unreferenced keys.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/byte-refs/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/byte-refs.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 exact-slim exact-sign exact-dense); fi
for exe in "${readers[@]}" exact-{indirect,plain,clash,limit}; do
  cp /binset/"$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
check_marker_result() {
  local status=0 expected=$1 exe=$2
  shift 2
  timeout 60 "$tmp/$exe" "$@" | cat >"$tmp/out" || status=$?
  if [[ $expected == reject ]]; then
    [[ $status == 2 && ! -s $tmp/out ]] && return 0
  elif [[ $status == 0 ]] && cmp -s "$tmp/out" <(echo "$expected"); then
    return 0
  fi
  echo "$exe expected $expected, got status $status and $(wc -c <"$tmp/out") bytes" >&2
  exit 1
}
while read -r name route op mode digest <&3; do
  [[ $mode == d ]] || continue
  file=$tmp/$name.parquet
  case $name in
    width1) known=2 ;;
    width2|mixed|null) known=3 ;;
    *) known=4 ;;
  esac
  predicate='s IS NOT NULL'
  if [[ $op == ne ]]; then
    predicate+=" AND s<>''::BLOB"
    known=$((known-1))
  fi
  answer=$(./duckdb -batch -bail -csv -noheader -c "SELECT count(DISTINCT s)
           FROM read_parquet('$file') WHERE $predicate")
  [[ $answer == "$known" ]] || { echo "$name $op $answer != $known"; exit 1; }
  # The same keys occur in every shard. Most dictionary entries are never
  # referenced, even in the 65,536-entry dictionary.
  files=("$file" "$file" "$file" "$file" "$file" "$file" "$file" "$file")
  echo "Checking $name $op $answer" >&2
  for sched in '' + '^'; do
    for reader in "${readers[@]}"; do
      check_marker_result "$answer" "$reader" s "$op" : % "$sched@" "${files[@]}"
    done
    if [[ $name != high ]]; then
      check_marker_result "$answer" exact-clash s "$op" : % "$sched@" "${files[@]}"
    fi
  done
  if [[ $name == width1 || $name == high ]]; then
    check_marker_result reject exact-indirect s "$op" : % @ "$file"
    check_marker_result "$answer" exact-plain s "$op" : % @ "$file"
  fi
  echo "$name $op matched $answer under three schedules"
done 3<"$tmp/expected"

scan_setup equal-none-small-exact
for sched in '' + '^'; do
  check_marker_result reject exact-limit small ne : % "$sched@" "${files[@]}"
done
check_marker_result reject exact-plain small ne : % @ "${files[@]}"
check_marker_result 4099 exact-indirect small ne : % @ "${files[@]}"
for reader in "${readers[@]}"; do
  check_marker_result 0 "$reader" small eq : % +@ "${files[@]}"
done
echo 'Detected both marker paths and rejected a full record budget before output'
scan_setup short-collisions-exact
for sched in '' + '^'; do
  check_marker_result 97 exact-clash collisions ne : % "$sched@" "${files[@]}"
done
echo 'Resolved all 97 keys at one slot and one tag'
n=0
for bad in "$tmp"/bad-*.parquet; do
  for exe in "${readers[@]}"; do
    check_marker_result reject "$exe" s ne : % +@ "$tmp/width2.parquet" "$bad"
  done
  n=$((n+1))
done
echo "$n corrupt ID streams rejected after a valid shard"
