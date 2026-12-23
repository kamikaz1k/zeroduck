#!/bin/bash
# Match known byte mutations across both page versions and both schedules.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
for batch in {0..4}; do
  files=(/inputs/cover/cover-"$batch"-*.parquet)
  [[ ${#files[@]} == 4 ]]
  printf -v paths "'%s'," "${files[@]}"
  read -r groups hash <"/inputs/cover/cover-$batch.txt"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
    SELECT '0x'||hex(s),count(*) FROM read_parquet([${paths%,}])
    WHERE s<>''::BLOB GROUP BY 1" | sort >"$tmp/reference"
  [[ $(wc -l <"$tmp/reference") == "$groups" ]]
  [[ $(sha256sum <"$tmp/reference" | cut -c1-64) == "$hash" ]]
  for exe in "$@"; do
    for sched in + '^'; do
      timeout 45 "$tmp/$exe" --by s s ne : '*' "$sched#" "${files[@]}" | sort >"$tmp/result"
      cmp "$tmp/result" "$tmp/reference"
      [[ $(timeout 45 "$tmp/$exe" s ne : % "$sched@" "${files[@]}") == "$groups" ]]
    done
    echo "$exe batch $batch, $groups keys, all counts and full groups match DuckDB and construction $hash"
  done
done
