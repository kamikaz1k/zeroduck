#!/bin/bash
# Fail on either of the changed branches in read-next. The detector
# is never timed. Check the same 100 files through both virtual devices.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in v47 read-route; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
for root in hits /host/hits; do
  export ORIGINAL=$root
  scan_setup phrases100
  stat -c '%Hd' "${files[@]}" | sort | uniq -c
  ./duckdb -batch -bail -noheader -csv -c "SET threads=8; $sql" >"$tmp/ref"
  for which in + '^'; do
    args[4]=${which}@
    timeout 60 "$tmp/v47" "${args[@]}" | cmp "$tmp/ref" -
    status=0
    timeout 60 "$tmp/read-route" "${args[@]}" | cat >"$tmp/out" || status=$?
    if [[ $root == hits ]]; then
      [[ $status == 0 ]]
      cmp "$tmp/ref" "$tmp/out"
      echo "$root $which new branch never taken, Q6 $(cat "$tmp/ref")"
    else
      [[ $status == 2 && ! -s "$tmp/out" ]]
      echo "$root $which new branch reached, Q6 detector exit 2 before output"
    fi
  done
done
