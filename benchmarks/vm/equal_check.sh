#!/bin/bash
# Compare every group under file and row group scheduling. Stage the
# same rows and lengths on ext4 for later latency and sampling runs.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
dir=/tmp/holdout/equality
mkdir -p "$dir"
cp /inputs/equality/* "$dir/"
(cd "$dir" && sha256sum -c --quiet /inputs/equality.sha256)
for exe in "$@"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/* "$dir"/expected
while read -r key groups rows bytes hash <&3; do
  [[ $key =~ ^(small|border|medium|longer)$ ]]
  for codec in none snappy; do
    files=("$dir/compare-$codec-"*.parquet)
    [[ ${#files[@]} == 8 ]]
    printf -v paths "'%s'," "${files[@]}"
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
      SELECT '0x'||hex($key),count(*) FROM read_parquet([${paths%,}])
      WHERE $key<>''::BLOB GROUP BY $key" | sort >"$tmp/answer"
    [[ $(wc -l <"$tmp/answer") == "$groups" && $(sha256sum <"$tmp/answer" |cut -c1-64) == "$hash" ]]
    for exe in "$@"; do
      for sched in + '^'; do
        echo "$key $codec $exe $sched" >&2
        timeout 60 "$tmp/$exe" --by "$key" "$key" ne : '*' "$sched#" "${files[@]}" |
          sort | cmp "$tmp/answer" -
        count=$(timeout 60 "$tmp/$exe" "$key" ne : '%' "$sched@" "${files[@]}")
        [[ $count == "$groups" ]]
      done
    done
    echo "$key $codec matched $groups groups across $rows rows and $bytes key bytes $hash"
  done
done 3<"$dir/expected"
