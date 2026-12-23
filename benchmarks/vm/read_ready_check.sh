#!/bin/bash
# Both aliases have the same bytes. Check that no hint result is needed
# for an answer, including after opening a file on a different device.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(v47 read-next read-ready read-fail)
for bin in "${readers[@]}" read-hit; do cp "/binset/$bin" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
for root in hits /host/hits; do
  stat -c '%n major=%Hd minor=%Ld' "$root/0.parquet"
  code=0
  timeout 60 "$tmp/read-hit" URL contains :google '*' @ "$root/0.parquet" >"$tmp/out" || code=$?
  if [[ $code == 2 && ! -s $tmp/out ]]; then
    echo "$root successful read preparation detected"
  elif [[ $code == 0 ]]; then
    "$tmp/v47" URL contains :google '*' @ "$root/0.parquet" | cmp - "$tmp/out"
    echo "$root no successful call detected"
  else
    echo "$root unexpected detector status $code"
    exit 1
  fi
done
files=(hits/1.parquet /host/hits/0.parquet hits/0.parquet /host/hits/1.parquet
       /host/hits/0.parquet hits/3.parquet hits/2.parquet /host/hits/2.parquet hits/1.parquet)
printf -v paths "'%s'," "${files[@]}"
for item in small contains distinct filter; do
  case $item in
    small) sql='count(*)'; pred='AdvEngineID<>0'; cmd=(AdvEngineID ne 0 '*') ;;
    contains) sql='count(*)'; pred="URL LIKE '%google%'"; cmd=(URL contains :google '*') ;;
    distinct) sql='count(DISTINCT UserID)'; pred=true; cmd=(UserID nn 0 %) ;;
    filter) sql='count(*)'; pred="Title<>'' AND DontCountHits=0"; cmd=(--and DontCountHits eq 0 Title ne : '*') ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT $sql
    FROM read_parquet([${paths%,}],binary_as_string=true) WHERE $pred;" >"$tmp/oracle"
  test -s "$tmp/oracle"
  for mode in @ +@ '^@'; do
    for bin in "${readers[@]}"; do
      timeout 90 "$tmp/$bin" "${cmd[@]}" "$mode" "${files[@]}" | cmp "$tmp/oracle" -
    done
    echo "$item $mode ${#readers[@]} matches $(cat "$tmp/oracle")"
  done
done
for bin in "${readers[@]}"; do
  for mode in @ +@ '^@'; do
    status=0
    timeout 60 "$tmp/$bin" SearchPhrase ne : '*' "$mode" /host/hits/0.parquet hits/1.parquet \
        "$tmp/missing.parquet" >"$tmp/result" || status=$?
    [[ $status == 2 && ! -s $tmp/result ]]
  done
done
echo '12 late rejections without output'
