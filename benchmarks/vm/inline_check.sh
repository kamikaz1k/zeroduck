#!/bin/bash
# Check physical observations, length-sensitive equality and bounded probe escape.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
cp -r /inputs/inline "$tmp/data"
(cd "$tmp/data" && sha256sum -c --quiet /inputs/inline.sha256)
for exe in "$@" ${REQUIRED:-} ${TRAP:-}; do
  cp /binset/"$exe" "$tmp/$exe"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb
files=("$tmp/data"/mixed-{0..7}.parquet)
files+=("${files[@]}")
printf -v paths "'%s'," "${files[@]}"
head -c 128 "${files[0]}" >"$tmp/damaged.parquet"
reject() {
  local code=0
  timeout 25 "$@" >"$tmp/out" || code=$?
  [[ $code == 2 && ! -s "$tmp/out" ]] || {
    echo "expected clean rejection for $1, code $code" >&2
    exit 1
  }
}
while read -r key count; do
  case $key in
    all) cmd=(starts_with :); pred='k IS NOT NULL' ;;
    nonempty) cmd=(ne :); pred="k<>''::BLOB" ;;
    empty) cmd=(eq :); pred="k=''::BLOB" ;;
    prefix) cmd=(starts_with :A); pred="starts_with(hex(k),'41')" ;;
    eq) cmd=(eq :A); pred="k='A'::BLOB" ;;
    contains) cmd=(contains :A); pred="regexp_matches(hex(k),'^(..)*41')" ;;
    *) exit 1 ;;
  esac
  sql="SELECT count(DISTINCT k) FROM read_parquet([${paths%,}]) WHERE $pred"
  [[ $(./duckdb -batch -bail -csv -noheader -c "$sql") == "$count" ]]
  for mode in @ +@ '^@'; do
    for exe in "$@"; do
      for ((r=0;r<${REPEATS:-4};r++)); do
        timeout 30 "$tmp/$exe" k "${cmd[@]}" '%' "$mode" "${files[@]}" >"$tmp/out" || {
          echo "$key $mode $exe run $r failed" >&2
          exit 1
        }
        cmp <(echo "$count") "$tmp/out" || {
          echo "$exe $key $mode expected $count got $(cat "$tmp/out")"
          exit 1
        }
      done
      reject "$tmp/$exe" k "${cmd[@]}" '%' "$mode" "${files[@]}" "$tmp/damaged.parquet"
    done
    echo "$key $mode $count matched ${REPEATS:-4} times per reader, damaged tail rejected"
  done
done <"$tmp/data/counts.txt"
for n in 132 133; do
  files=()
  for ((i=0;i<8;i++)); do files+=("$tmp/data/limit-$n.parquet"); done
  for mode in +@ '^@'; do
    for exe in "$@" ${REQUIRED:-} ${TRAP:-}; do
      if [[ $exe == ${TRAP:-} && $n == 133 ]]; then
        reject "$tmp/$exe" k starts_with : % "$mode" "${files[@]}"
        continue
      fi
      timeout 25 "$tmp/$exe" k starts_with : % "$mode" "${files[@]}" >"$tmp/out"
      cmp <(echo "$n") "$tmp/out" || { echo "limit $n $exe $mode failed"; exit 1; }
    done
    echo "$n keys $mode matched, including the expected result of each control"
  done
done
