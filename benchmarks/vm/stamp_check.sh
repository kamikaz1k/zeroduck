#!/bin/bash
# The shaped readers choose one reducer and partition by low six bits.
# Compare with an independent construction and with DuckDB. Negative
# witnesses must fail before dereferencing a poisoned index or printing.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/stamps/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/stamps.sha256)
files=("$tmp"/part-*.parquet)
(("${#files[@]}"==8))
readers=(v47 reduce-index stamp-{index,clear,clash,small,poison,shaped})
witnesses=(stamp-{unclear,reuse,spill,grow})
for exe in "${readers[@]}" "${witnesses[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/{v47,reduce-index,stamp-*,*.csv}
for mode in bytes ints; do
  case "$mode" in
    bytes) cmd=(--by s s starts_with : u); group=s; project="'0x'||hex(s)" ;;
    ints) cmd=(--by g ok eq 1 u); group=g; project="coalesce(g::VARCHAR,'NULL')" ;;
  esac
  ./duckdb -batch -bail -noheader -csv -c "SET threads=8; SELECT $project,count(DISTINCT u)
      FROM read_parquet('$tmp/part-*.parquet') GROUP BY $group" | sort >"$tmp/ref"
  cmp "$tmp/$mode.csv" "$tmp/ref"
  for sched in '' + '^'; do
    for exe in "${readers[@]}" "${witnesses[@]}"; do
      echo "$mode $sched $exe" >&2
      status=0
      timeout 45 "$tmp/$exe" "${cmd[@]}" "$sched#d" "${files[@]}" | cat >"$tmp/result" || status=$?
      if [[ -n $sched && " ${witnesses[*]} " == *" $exe "* ]]; then
        [[ $status == 2 && ! -s "$tmp/result" ]] || { echo "missing $exe witness $status"; exit 1; }
        echo "$mode $sched $exe detected without output"
      else
        [[ $status == 0 ]] || { echo "unexpected $exe failure $status"; exit 1; }
        sort -s -C -t, -k2,2nr "$tmp/result"
        sort "$tmp/result" | cmp "$tmp/ref" -
      fi
    done
    echo "$mode $sched all checks passed"
  done
done
