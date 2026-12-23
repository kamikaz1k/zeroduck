#!/bin/bash
# Replay the cold prefix after crossing the reservation threshold in both directions.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d ./growth-verify.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@" grow-early; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
sortkeys() { sort --parallel=3 -S 160M -T "$tmp"; }
scan_setup large-3-exact
first=${files[0]}
# The cofinal repetition revisits entries installed before and after
# crossing 64 MiB, including the same ten keys in every shard.
files=("${files[0]}" "${files[1]}" "${files[2]}" "${files[2]}" "${files[1]}" "${files[0]}")
printf -v paths "'%s'," "${files[@]}"
./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB';
  SELECT '0x'||hex(k),count(*) FROM read_parquet([${paths%,}]) WHERE k<>''::BLOB GROUP BY 1" |
  sortkeys >"$tmp/oracle"
groups=$((3*(1<<20)+10))
[[ $(wc -l <"$tmp/oracle") == "$groups" ]]
awk -F, '$2==2 {low++} $2>2 && $2%6==0 {high++} END {exit !(low==3145728 && high==10)}' "$tmp/oracle"
echo "$groups keys $(sha256sum <"$tmp/oracle")"
for schedule in '' + '^'; do
  [[ $(timeout 60 "$tmp/grow-early" k ne : % "$schedule@" "$first") == 1048586 ]]
  status=0
  timeout 60 "$tmp/grow-early" k ne : % "$schedule@" "${files[@]}" >"$tmp/test" || status=$?
  [[ $status == 2 && ! -s "$tmp/test" ]] || { echo "no early switch $schedule status=$status"; exit 1; }
  echo "$schedule early switch detected only on the larger input"
  for exe in "$@"; do
    [[ $(timeout 90 "$tmp/$exe" k ne : % "$schedule@" "${files[@]}") == "$groups" ]]
    timeout 90 "$tmp/$exe" --by k k ne : '*' "$schedule#" "${files[@]}" | sortkeys | cmp "$tmp/oracle" -
    echo "$schedule $exe matched every group and the distinct count"
  done
done
