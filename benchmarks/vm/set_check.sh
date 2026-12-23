#!/bin/bash
# Exercise distinct string presence with and without materialized dictionaries.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp "/binset/$exe" "$tmp/$exe"; done
sha256sum ./duckdb "$tmp"/*
if [[ -n ${LIMIT:-} ]]; then
  cp "/binset/$LIMIT" "$tmp/limit"
  sha256sum "$tmp/limit"
fi
for dataset in short big; do
  case $dataset in
    short) files=(/tmp/holdout/short/part-*.parquet)
           columns='single collisions be7 le3 letters utf8 variable' ;;
    big) files=(/tmp/holdout/rank-spans/spans-*.parquet)
         columns=s ;;
  esac
  [[ ${#files[@]} == 8 ]]
  # Duplicate complete inputs as well as values within files.
  files+=("${files[@]}")
  printf -v paths "'%s'," "${files[@]}"
  for key in $columns; do
    for kind in ne starts_with; do
      predicate="$key<>''::BLOB"
      if [[ $kind == starts_with ]]; then predicate="$key IS NOT NULL"; fi
      sql="SELECT count(DISTINCT $key) FROM read_parquet([${paths%,}]) WHERE $predicate"
      expected=$(./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql")
      [[ $expected =~ ^[1-9][0-9]*$ ]]
      if [[ $key == collisions ]]; then
        if [[ $kind == ne ]]; then [[ $expected == 97 ]]; else [[ $expected == 98 ]]; fi
      fi
      for mode in @ +@ '^@'; do
        args=("$key" "$kind" : % "$mode")
        for exe in "$@"; do
          timeout 60 "$tmp/$exe" "${args[@]}" "${files[@]}" >"$tmp/out" ||
            { echo "$dataset $key $kind $mode $exe failed"; exit 1; }
          cmp <(echo "$expected") "$tmp/out" ||
            { echo "$dataset $key $kind $mode $exe expected $expected"; head "$tmp/out"; exit 1; }
        done
        if [[ -n ${LIMIT:-} && $key == collisions ]]; then
          timeout 60 "$tmp/limit" "${args[@]}" "${files[@]}" >"$tmp/out"
          cmp <(echo "$expected") "$tmp/out"
        fi
        if [[ -n ${LIMIT:-} && $dataset == big ]]; then
          status=0
          timeout 60 "$tmp/limit" "${args[@]}" "${files[@]}" >"$tmp/out" || status=$?
          [[ $status == 2 && ! -s $tmp/out ]] || { echo "limit $mode $kind $status"; exit 1; }
          echo "$key $kind $mode no output at forced capacity"
        fi
      done
      echo "$dataset $key $kind $expected distinct values, serial and both schedules"
    done
  done
done
