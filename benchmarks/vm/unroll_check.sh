#!/bin/bash
# Route every different byte key to the same last primary slot.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R /inputs/session-data "$tmp/data"
(cd "$tmp/data" && sha256sum -c --quiet /inputs/session-data.sha256)
readers=(unroll-{plain,next,miss,last,same})
witnesses=(unroll-{one,two,three,equal})
for exe in "${readers[@]}" "${witnesses[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/unroll-*
for generation in a b; do
  files=("$tmp/data/$generation/"*.parquet)
  [[ ${#files[@]} == 8 ]]
  for kind in distinct count pairs multi; do
    field=0
    case "$kind" in
      distinct) prefix=(s starts_with :); measure=%; mode=@; select='count(DISTINCT s)'; tail= ;;
      count) prefix=(--by s s starts_with :); measure='*'; mode='#'; select="'0x'||hex(s),count(*)"; tail='GROUP BY s';field=2 ;;
      pairs) prefix=(--by s s starts_with :); measure=n; mode='#d'; select="'0x'||hex(s),count(DISTINCT n)"; tail='GROUP BY s';field=2 ;;
      multi) prefix=(--by s s starts_with :); measure=n; mode='#c1'
        select="coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)"; tail='GROUP BY s,n ORDER BY 3 DESC LIMIT 1';field=3 ;;
    esac
    ./duckdb -batch -bail -noheader -csv -c "SET threads=8; SELECT $select
      FROM read_parquet('$tmp/data/$generation/*.parquet') WHERE s IS NOT NULL $tail" | sort >"$tmp/ref"
    [[ -s "$tmp/ref" ]]
    for schedule in '' '+' '^'; do
      args=("${prefix[@]}" "$measure" "$schedule$mode" "${files[@]}")
      for exe in "${readers[@]}"; do
        echo "$generation $kind $schedule $exe" >&2
        timeout 40 "$tmp/$exe" "${args[@]}" >"$tmp/out"
        if ((field)); then sort -C -s -t, -k"$field,${field}nr" "$tmp/out"; fi
        sort "$tmp/out" | cmp - "$tmp/ref"
      done
      echo "$generation $kind $schedule$mode all five readers matched"
      if [[ -n "$schedule" && $kind == count ]]; then
        for exe in "${witnesses[@]}"; do
          status=0
          timeout 40 "$tmp/$exe" "${args[@]}" >"$tmp/out" || status=$?
          [[ $status == 2 && ! -s "$tmp/out" ]] ||
            { echo "$exe expected code 2 before output, got $status"; exit 1; }
        done
        echo "$generation $schedule$mode all three tag misses and equal-tag check observed"
      fi
    done
  done
done
