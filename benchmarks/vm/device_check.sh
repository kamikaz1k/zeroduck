#!/bin/bash
# Alternate the mount on consecutive files. Repeat one path and open it
# through both aliases so that a classification tied to a worker cannot pass.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=("${READER:?}" device-failed normal-failed)
for bin in "${readers[@]}"; do cp "/binset/$bin" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
stat -c '%n dev=%D major=%Hd minor=%Ld block=%o' hits/0.parquet /host/hits/0.parquet
[[ $(stat -c %Hd hits/0.parquet) != 0 && $(stat -c %Hd /host/hits/0.parquet) == 0 ]]
check_count() {
  local name=$1 pred=$2 mode=$3 sql=$4 paths bin
  shift 4
  printf -v paths "'%s'," "${files[@]}"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
    SELECT $sql FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $pred;" >"$tmp/oracle"
  test -s "$tmp/oracle"
  for bin in "${readers[@]}"; do
    timeout 45 "$tmp/$bin" "$@" "$mode" "${files[@]}" >"$tmp/result"
    cmp "$tmp/oracle" "$tmp/result" || { echo "$name $mode $bin"; exit 1; }
  done
  echo "$name $mode ${#readers[@]} matched $(cat "$tmp/oracle")"
}
files=(hits/1.parquet /host/hits/0.parquet hits/0.parquet /host/hits/1.parquet
       /host/hits/0.parquet hits/3.parquet hits/2.parquet /host/hits/2.parquet hits/1.parquet)
for mode in '@' '+@' '^@'; do
  check_count small 'AdvEngineID<>0' "$mode" 'count(*)' AdvEngineID ne 0 '*'
  check_count contains "URL LIKE '%google%'" "$mode" 'count(*)' URL contains :google '*'
  check_count distinct 'true' "$mode" 'count(DISTINCT UserID)' UserID nn 0 '%'
  check_count filter "Title<>'' AND DontCountHits=0" "$mode" 'count(*)' --and DontCountHits eq 0 Title ne : '*'
done
# A valid first file followed by a failed open must never emit a subtotal.
for bin in "${readers[@]}"; do
  for mode in '@' '+@' '^@'; do
    status=0
    timeout 15 "$tmp/$bin" SearchPhrase ne : '*' "$mode" /host/hits/0.parquet hits/1.parquet \
      "$tmp/missing.parquet" >"$tmp/result" || status=$?
    [[ $status == 2 && ! -s $tmp/result ]] || exit 1
  done
done
echo '9 clean late rejections'
