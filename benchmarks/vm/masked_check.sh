#!/bin/bash
# Check every lane in masked numeric groups, including fully rejected quartets.
set -euo pipefail
export LC_ALL=C HOME=/tmp
dir=/tmp/holdout/masked-ids
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp /binset/"$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
if [[ -n ${DETECT:-} ]]; then cp /binset/"$DETECT" "$tmp/"; sha256sum "$tmp/$DETECT"; fi
for bits in 32 64; do
  for width in {17..24}; do
    root=$dir/wide-id-mask-$bits-$width
    file=$root.parquet
    for kind in d c10; do
      args=(--by s s ne : k)
      if [[ $kind == d ]]; then
        select="'0x'||hex(s),count(DISTINCT k) n"
        group=1
      else
        select="k,'0x'||hex(s),count(*) n"
        group=1,2
      fi
      ./duckdb -batch -bail -csv -noheader -c "SET threads=2; SELECT $select FROM read_parquet('$file') WHERE s<>''::BLOB GROUP BY $group ORDER BY n DESC;" >"$tmp/ref"
      [[ -s "$tmp/ref" ]]
      if [[ -n ${DETECT:-} ]]; then
        code=0
        "$tmp/$DETECT" "${args[@]}" "#$kind" "$file" >"$tmp/out" || code=$?
        [[ $code == 2 && ! -s "$tmp/out" ]] || { echo "$root $kind no masked gather"; exit 1; }
      fi
      for exe in "$@"; do
        for sched in + '^'; do
          mode="$sched#$kind"
          timeout 15 "$tmp/$exe" "${args[@]}" "$mode" "$file" >"$tmp/out" &&
            cmp "$tmp/ref" "$tmp/out" || { echo "$root $mode $exe failed"; exit 1; }
          for lane in {0..7}; do
            code=0
            timeout 15 "$tmp/$exe" "${args[@]}" "$mode" "$file" "$root-bad-$lane.parquet" >"$tmp/out" || code=$?
            [[ $code == 2 && ! -s "$tmp/out" ]] || { echo "$root $mode $exe lane $lane $code"; exit 1; }
          done
        done
      done
      echo "$bits $width $kind both schedules and eight corrupt lanes verified"
    done
  done
done
