#!/bin/bash
# The two detectors return 2 only if an accepted page bound bypassed decode.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@" page-early-miss page-early-hit; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
for name in plain mixed checked nullable nostats dict empty v2; do
  file=/inputs/page-order/$name.parquet
  for predicate in nonempty below inside; do
    case $predicate in
      nonempty) op=ne; value=:; where="s<>''" ;;
      below) op=lt; value=:0; where="s<'0'" ;;
      inside) op=ge; value=:082; where="s>='082'" ;;
    esac
    for sched in @ +@ ^@; do
      files=("$file")
      if [[ $sched != @ ]]; then files+=("$file" "$file" "$file" "$file" "$file" "$file" "$file"); fi
      printf -v paths "'%s'," "${files[@]}"
      ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
        SELECT count(*) FROM read_parquet([${paths%,}]) WHERE $where" >"$tmp/reference"
      for exe in "$@"; do
        timeout 15 "$tmp/$exe" s "$op" "$value" '*' "$sched" "${files[@]}" >"$tmp/out"
        cmp "$tmp/reference" "$tmp/out" || { echo "mismatch $exe $name $predicate $sched"; exit 1; }
      done
      if [[ $sched == @ && $predicate == nonempty ]]; then
        for probe in page-early-miss page-early-hit; do
          expect=0
          case $name:$probe in
            plain:*|mixed:page-early-hit|checked:page-early-hit|nullable:page-early-hit) expect=2 ;;
          esac
          code=0
          timeout 15 "$tmp/$probe" s "$op" "$value" '*' @ "$file" >"$tmp/out" || code=$?
          echo "$name $probe exit $code"
          [[ $code == "$expect" ]]
          if ((expect)); then [[ ! -s "$tmp/out" ]]; else cmp "$tmp/reference" "$tmp/out"; fi
        done
      fi
    done
  done
  echo "$name matches all three predicates under all three schedules"
done
