#!/bin/bash
# Include byte zero, embedded NULs and equal-hash keys. Compare every group.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in "$@"; do
  cp /binset/"$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb
if [[ -n ${DETECT:-} ]]; then
  # The detector differs only in routing the wraparound edge to exit 2.
  # Six or more zero-hash keys must fill slots 0..3 and the last slot.
  cp /binset/"$DETECT" "$tmp/wrap"
  sha256sum "$tmp/wrap"
  for sched in + '^'; do
    scan_setup short-single-group
    [[ $(timeout 45 "$tmp/wrap" single ne : % "$sched@" "${files[@]}") == 256 ]]
    scan_setup short-collisions-group
    for kind in exact top; do
      args=(collisions ne : % "$sched@")
      if [[ $kind == top ]]; then args=(--by collisions collisions ne : '*' "$sched#10"); fi
      status=0
      timeout 45 "$tmp/wrap" "${args[@]}" "${files[@]}" >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "wrap $kind $sched $status"; exit 1; }
      echo "wrap $kind $sched detected, no partial output"
    done
  done
fi
for key in single {be,le}{2..16} digits letters utf8 variable collisions; do
  scan_setup short-"$key"-group
  sql="SELECT '0x'||hex($key),count(*) FROM read_parquet([${paths%,}]) WHERE $key<>''::BLOB GROUP BY 1;"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/oracle"
  count=$(wc -l <"$tmp/oracle")
  expected=16387
  if [[ $key == collisions ]]; then expected=97; fi
  if [[ $key == single ]]; then expected=256; fi
  [[ $count == "$expected" ]]
  for sched in + '^'; do
    for exe in "$@"; do
      timeout 45 "$tmp/$exe" --by "$key" "$key" ne : '*' "$sched#" "${files[@]}" | sort >"$tmp/out"
      cmp "$tmp/out" "$tmp/oracle"
      [[ $(timeout 45 "$tmp/$exe" "$key" ne : % "$sched@" "${files[@]}") == "$count" ]]
    done
  done
  echo "$key $count distinct, both schedules, all groups matched $(sha256sum <"$tmp/oracle")"
done
