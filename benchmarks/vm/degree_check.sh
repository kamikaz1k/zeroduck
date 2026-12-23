#!/bin/bash
# Compare every group and force the first-claim, collision and fallback paths.
set -euo pipefail
export LC_ALL=C HOME=/tmp
(($#>0))
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dir=/tmp/holdout/degree
mkdir -p "$dir"
cp /inputs/degree/* "$dir/"
(cd "$dir" && sha256sum -c --quiet /inputs/degree.sha256)
for exe in "$@" first-zero first-claim first-duplicate first-small; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$dir/expected"
while read -r shape groups pairs present digest <&3; do
  files=("$dir"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  cmd=(--by s s starts_with : u)
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(s),count(DISTINCT u)
    FROM read_parquet('$dir/$shape-*.parquet') WHERE s IS NOT NULL GROUP BY s" | sort >"$tmp/ref"
  [[ $(wc -l <"$tmp/ref") == "$groups" && $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  awk -F, -v p="$pairs" -v n="$present" '{ total+=$2; live+=($2>0) } END { exit total!=p || live!=n }' "$tmp/ref"
  for sched in '' + '^'; do
    readers=("$@" first-small)
    if [[ $shape == edges || $shape == zero ]]; then
      readers+=(first-zero first-claim first-duplicate)
    fi
    for exe in "${readers[@]}"; do
      echo "$shape $sched#d $exe" >&2
      status=0
      timeout 80 "$tmp/$exe" "${cmd[@]}" "$sched#d" "${files[@]}" >"$tmp/out" || status=$?
      if [[ -n $sched && ( $exe == first-claim || $exe == first-duplicate ) ]]; then
        [[ $status == 2 && ! -s $tmp/out ]] || { echo "missing detector $exe $status"; exit 1; }
      else
        [[ $status == 0 ]]
        sort -s -t, -k2,2nr -C "$tmp/out"
        sort "$tmp/out" | cmp "$tmp/ref" -
      fi
    done
  done
  echo "$shape $groups groups, $pairs pairs, $present nonzero counts, three schedules matched $digest"
done 3<"$dir/expected"
