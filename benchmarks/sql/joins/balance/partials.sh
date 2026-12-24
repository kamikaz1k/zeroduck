#!/bin/bash
# Untimed. Each result is checked against DuckDB and an archived answer.
set -euo pipefail
export HOME=/tmp LC_ALL=C
d=$1
s=$2
root=/scripts/sql/joins
source "$root/inputs.sh"
p=$d/partials
mkdir -p "$p"
cp "$s/partials/readers.txt" "$p/"
while read -r sig file size; do
  cp "$s/partials/$file" "$p/"
  chmod u+x "$p/$file"
done < "$p/readers.txt"
(cd "$p"; awk '{print $1"  "$2}' readers.txt | sha256sum -c --quiet)
(cd "$d"; sha256sum -c --quiet fixtures.sha256)
cd /store/parquet
{
  echo "worker lists 6"
  ./duckdb --version
  sha256sum ./duckdb "$p/readers.txt" "$root/balance/partials.hex" "$root/cases.tsv" "$d/holdout.tsv" \
    "$d/fixtures.sha256" "$d/inputs.log" | awk '{print $1}'
} >&2
declare -A expected
while read -r key answer; do expected[$key]=$answer; done < <(cat "$root/answers.txt" "$root/holdout-answers.txt")
echo case,groups,width,round,slots
orders=("1 4 8" "8 4 1" "4 8 1" "1 8 4" "8 1 4" "4 1 8")
done_count=0
while IFS=$'\t' read -r label kind build sql; do
  join_input_files "$d" "$kind" "$build"
  printf -v paths "'%s'," "${files[@]}"
  ./duckdb -batch -bail -csv -noheader -nullvalue NULL -c \
    "SET threads=8; CREATE TEMP VIEW t AS SELECT * FROM read_parquet([${paths%,}]); CREATE TEMP VIEW d AS SELECT * FROM read_parquet('$dimension'); $sql" > "$p/want"
  answer=$(sha256sum < "$p/want")
  digest=$(printf %s "$sql" | sha256sum)
  [[ ${answer%% *} == "${expected[$label]}" ]]
  groups=$(wc -l < "$p/want")
  for ((i=0;i<6;i++)); do
    for width in ${orders[i]}; do
      taskset -c "0-$((width-1))" "$p/buffered-policy-$width" --sql "$sql" '' "$dimension" \
        "${files[@]}" > "$p/output" 2>"$p/counts"
      cmp "$p/want" "$p/output" >&2
      [[ $(wc -c < "$p/counts") == $((8*width)) ]]
      printf '%s,%s,%d,%d,' "$label" "$groups" "$width" "$((i+1))"
      od -An -tu8 -w8 -v "$p/counts" | awk '{print $1}' | paste -sd'|' -
    done
  done
  echo verified "$label" "${#files[@]}" "${digest%% *}" "${answer%% *}" >&2
  ((++done_count))
done < <(cat "$root/cases.tsv" "$d/holdout.tsv" | grep -E '^(nation10|random-groups|random-key-dense|random-key-gap|supplier-key-dense)[[:space:]]')
[[ $done_count == 5 ]]
echo "complete $done_count" >&2
