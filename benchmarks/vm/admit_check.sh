#!/bin/bash
# Compare both key outputs under forced, shared collisions. Three detectors
# must reject before output, and run to completion on their negative controls.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for exe in admit-{two,four,hint,clash,wide,repeat,odd,turn}; do
  cp /binset/"$exe" "$tmp/"
done
sha256sum ./duckdb "$tmp"/*
reject() {
  local code=0
  timeout 45 "$@" >"$tmp/out" || code=$?
  [[ $code == 2 && ! -s "$tmp/out" ]] || { echo "$1 expected rejection, code $code"; exit 1; }
}
small=/inputs/byte-refs/width1.parquet
[[ $(./duckdb -batch -bail -csv -noheader -c "SELECT count(DISTINCT s) FROM read_parquet('$small') WHERE s<>''::BLOB") == 1 ]]
few=()
for ((i=0;i<8;i++)); do few+=("$small"); done
scan_setup short-single-group
# All 256 byte values, including 0. Add a second pass in reverse shard
# order so that every worker sees keys from previously occupied slots.
reverse=()
for ((i=${#files[@]}-1;i>=0;i--)); do reverse+=("${files[i]}"); done
files+=("${reverse[@]}")
printf -v paths "'%s'," "${files[@]}"
./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(single),count(*) FROM read_parquet([${paths%,}]) WHERE single<>''::BLOB GROUP BY 1" | sort >"$tmp/oracle"
[[ $(wc -l <"$tmp/oracle") == 256 ]]
sha256sum "$small" "$tmp/oracle"
for sched in '' + '^'; do
  for exe in admit-{wide,turn,two,four,hint}; do
    [[ $(timeout 30 "$tmp/$exe" s ne : % "$sched@" "${few[@]}") == 1 ]]
  done
  # A single dictionary has two entries at most. Re-reading the same
  # shard must see the already-admitted prefix, even if entries are unused.
  reject "$tmp/admit-repeat" s ne : % "$sched@" "${few[@]}"
  echo "$sched repeated key seen, no secondary diversion or overflow"
  for op in exact group; do
    args=(single ne : % "$sched@")
    if [[ $op == group ]]; then args=(--by single single ne : '*' "$sched#"); fi
    reject "$tmp/admit-turn" "${args[@]}" "${files[@]}"
    for exe in admit-{two,four,hint,clash,odd}; do
      timeout 60 "$tmp/$exe" "${args[@]}" "${files[@]}" | sort >"$tmp/out"
      if [[ $op == group ]]; then
        cmp "$tmp/out" "$tmp/oracle"
      else
        [[ $(cat "$tmp/out") == 256 ]]
      fi
      echo "$sched $op $exe matched, odd overflow detector fired"
    done
  done
done
scan_setup large-3-exact
./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/exact"
[[ $(cat "$tmp/exact") == 3145738 ]]
for sched in '' + '^'; do
  reject "$tmp/admit-wide" k ne : % "$sched@" "${files[@]}"
  for exe in admit-{two,four,hint}; do
    timeout 60 "$tmp/$exe" k ne : % "$sched@" "${files[@]}" | cmp "$tmp/exact" -
  done
  echo "$sched 3145738 keys matched, direct secondary detector fired"
done
