#!/bin/bash
# Compare every observed key, including collisions and NULL-only measures.
set -euo pipefail
export LC_ALL=C HOME=/tmp
dir=/tmp/holdout/int-refs
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp /binset/"$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
if [[ -n ${DETECT:-} ]]; then
  cp /binset/"$DETECT" "$tmp/"
  sha256sum "$tmp/$DETECT"
  for f in "$dir"/int-refs-{32,64}-{0,2,unused}.parquet; do
    code=0
    "$tmp/$DETECT" k nn 0 u '#d' "$f" >"$tmp/out" || code=$?
    [[ $code == 2 && ! -s $tmp/out ]] || { echo "did not enter cache on $f"; exit 1; }
  done
  echo 'Observed direct path on six dictionary inputs'
  code=0
  "$tmp/$DETECT" RegionID nn 0 UserID '+#d10' hits/{0..7}.parquet >"$tmp/out" || code=$?
  [[ $code == 2 && ! -s $tmp/out ]] || { echo "did not enter cache on Q9"; exit 1; }
  echo 'Observed direct path on Q9'
fi
for bits in 32 64; do
  root=$dir/int-refs-$bits
  for shape in unused 0 2 mixed; do
    files=("$root-$shape.parquet")
    if [[ $shape == mixed ]]; then files=("$root"-{0..4}.parquet "$root"-{4..0}.parquet); fi
    printf -v paths "'%s'," "${files[@]}"
    for term in nn negative zero range; do
      case $term in
        nn) op=nn; val=0; where='k IS NOT NULL' ;;
        negative) op=lt; val=0; where='k<0' ;;
        zero) op=eq; val=0; where='k=0' ;;
        range) op=lt; val='1|gt7'; where='k<1 OR k>7' ;;
      esac
      ./duckdb -batch -bail -csv -noheader -c "SET threads=2; SELECT k,count(DISTINCT u) n FROM read_parquet([${paths%,}]) WHERE $where GROUP BY 1 ORDER BY n DESC;" >"$tmp/ref"
      for sched in '' + '^'; do
        for exe in "$@"; do
          timeout 25 "$tmp/$exe" k "$op" "$val" u "$sched#d" "${files[@]}" >"$tmp/out" &&
            cmp "$tmp/ref" "$tmp/out" || { echo "failed $bits $shape $term $sched $exe"; exit 1; }
        done
      done
      echo "$bits $shape $term $(sha256sum <"$tmp/ref")"
    done
  done
  for sched in '' + '^'; do
    for exe in "$@"; do
      code=0
      timeout 25 "$tmp/$exe" k nn 0 u "$sched#d" "$root"-{unused,bad}.parquet >"$tmp/out" || code=$?
      [[ $code == 2 && ! -s $tmp/out ]] || { echo "$bits $sched $exe bad $code"; exit 1; }
    done
  done
  echo "$bits late invalid IDs rejected"
done
