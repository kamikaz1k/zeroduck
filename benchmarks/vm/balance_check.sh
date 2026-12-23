#!/bin/bash
# Stress file occurrence ownership. Run in the guest after tests/balance.py.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${READER:?}" "$tmp/reader"
cp -r /binset/balance "$tmp/data"
sha256sum "$tmp/reader" ./duckdb
for sequence in 70 034271 71200000 00000007684375001 00000000000010372001700006747; do
  files=()
  for ((i=0;i<${#sequence};i++)); do
    files+=("$tmp/data/balance-${sequence:i:1}.parquet")
  done
  printf -v paths "'%s'," "${files[@]}"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
    SELECT g,count(*),sum(a),count(a),min(a),max(a),sum(a)::VARCHAR||'/'||count(a)::VARCHAR
    FROM read_parquet([${paths%,}],union_by_name=true) GROUP BY g ORDER BY g" >"$tmp/expected"
  for mode in '+#' '^#'; do
    for ((i=0;i<${REPEATS:-12};i++)); do
      timeout 10 "$tmp/reader" g nn 0 a "$mode" "${files[@]}" >"$tmp/result"
      cmp "$tmp/expected" "$tmp/result"
      status=0
      timeout 10 "$tmp/reader" g nn 0 a "$mode" "${files[@]}" "$tmp/data/balance-damaged.parquet" >"$tmp/result" || status=$?
      [[ $status == 2 && ! -s $tmp/result ]] || { echo "$sequence $mode bad failure $status"; exit 1; }
    done
    echo "$sequence $mode ${REPEATS:-12} successful runs and late rejections, $(wc -l <"$tmp/expected") groups $(sha256sum <"$tmp/expected")"
  done
done
