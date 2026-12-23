#!/bin/bash
# Verify the arena choice, private-worker fallback and late scan errors.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in "$@"; do
  cp /binset/"$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe" >&2
done
sha256sum ./duckdb >&2
for item in ${CASES:-phrases8 top8 self-spread-group self-many-group self-many-exact exact-Title-8 exact-URL-8}; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; fi
  echo "$item $(sha256sum <"$tmp/oracle")"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  [[ ${args[mode]} == +* ]]
  for sched in + '^'; do
    args[mode]="$sched${args[mode]:1}"
    for exe in "$@"; do
      for ((i=1;i<=${REPEATS:-3};i++)); do
        timeout 60 "$tmp/$exe" "${args[@]}" >"$tmp/out" ||
          { echo "$item $sched $exe $i failed"; exit 1; }
        if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
        cmp "$tmp/oracle" "$tmp/out" ||
          { echo "$item $sched $exe $i mismatch"; exit 1; }
      done
      # The last shard has a valid prefix, but no footer.
      head -c 512 "${files[0]}" >"$tmp/short.parquet"
      status=0
      timeout 60 "$tmp/$exe" "${args[@]}" "$tmp/short.parquet" >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s "$tmp/out" ]] ||
        { echo "$item $sched $exe damage $status"; exit 1; }
      echo "$item $sched $exe ${REPEATS:-3} matches, late truncation rejected"
    done
  done
done
