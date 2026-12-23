#!/bin/bash
# Check when each original count-only command first works on its exact files.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for item in adcount adgroups URL Title MobilePhoneModel google100; do
 scan_setup "$item"; echo "test $item"
 ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
 start=15
 if [[ $item == ad* ]]; then start=10; fi
 for ((v=start;v<=32;v++)); do
  cp "/binset/archive-v$v" "$tmp/reader"
  status=0; timeout 45 "$tmp/reader" "${args[@]}" >"$tmp/out" || status=$?
  if [[ $status == 0 ]]; then
   cmp "$tmp/ref" "$tmp/out"; echo "$item v$v matched $(sha256sum <"$tmp/out"|cut -c1-64)";break
  fi
  [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "$item v$v error $status";exit 1; }
  echo "$item v$v rejected without output"
 done
 ((v<=32))
done
