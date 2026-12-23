#!/bin/bash
# Validate exact membership and whole-query rejection at the second barrier.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=("${READER:?}" reuse-none reuse-part reuse-private reuse-empty)
cp /binset/reuse-fail "$tmp/"
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
for item in users1 users4 users8 bin-collide bin-chain bin-mixed bin-skew-32 bin-skew-33 bin-same-65 bin-unique bin-hot; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  [[ $(cat "$tmp/oracle") =~ ^[0-9]+$ ]]
  for mode in '+@' '^@'; do
    args[4]=$mode
    for exe in "${readers[@]}"; do
      timeout 30 "$tmp/$exe" "${args[@]}" >"$tmp/out" || { echo "$item $mode $exe failed"; exit 1; }
      cmp "$tmp/oracle" "$tmp/out" || { echo "$item $mode $exe"; exit 1; }
    done
    echo "$item $mode ${#readers[@]} matched $(cat "$tmp/oracle")"
  done
done
for ORIGINAL in "$PWD/hits" /host/hits; do
  scan_setup users8
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  for mode in '+@' '^@'; do
    args[4]=$mode
    for ((i=0;i<${REPEATS:-16};i++)); do
      timeout 30 "$tmp/$READER" "${args[@]}" >"$tmp/out"
      cmp "$tmp/oracle" "$tmp/out"
      s=0
      timeout 30 "$tmp/reuse-fail" "${args[@]}" >"$tmp/out" || s=$?
      [[ $s == 2 && ! -s $tmp/out ]] || { echo "$item $mode late failure $s"; exit 1; }
    done
    echo "users8 $ORIGINAL $mode ${REPEATS:-16} matches and late rejections"
  done
done
