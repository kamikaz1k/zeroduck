#!/bin/bash
# Independently constructed and DuckDB answers must match, including the
# empty key with an inline zero, 1 MiB bytes, NULLs and post-refill tails.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
cp /inputs/reservations/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/reservations.sha256)
for exe in "$@"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/keys-*.parquet
for exe in "$@"; do sha256sum "$tmp/$exe"; done
files=("$tmp"/keys-*.parquet)
[[ ${#files[@]} == 8 ]]
case_output() {
  case $kind in
    counts|distinct) sort ;;
    *) cat ;;
  esac
}
from="FROM read_parquet('$tmp/keys-*.parquet') WHERE s IS NOT NULL"
while read -r kind hash <&3; do
  cmd=(--by s s starts_with : '*')
  mode='#'
  case $kind in
    scalar) sql="SELECT count(DISTINCT s) $from"; cmd=(s starts_with : %); mode=@ ;;
    counts) sql="SELECT '0x'||hex(s),count(*) $from GROUP BY s" ;;
    distinct) sql="SELECT '0x'||hex(s),count(DISTINCT n) $from GROUP BY s"; cmd[5]=n; mode='#d' ;;
    top) sql="SELECT '0x'||hex(s),count(*) c $from GROUP BY s ORDER BY c DESC LIMIT 10"; mode='#10' ;;
    composite) sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) c $from GROUP BY s,n ORDER BY c DESC LIMIT 10"; cmd[5]=n; mode='#c10' ;;
    *) exit 1 ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | case_output >"$tmp/answer"
  [[ $(sha256sum <"$tmp/answer" | cut -c1-64) == "$hash" ]] || { echo "unexpected oracle $kind"; exit 1; }
  for exe in "$@"; do
    for sched in '' + '^'; do
      if [[ $exe == *-must ]]; then
        [[ -n $sched && ( $kind == top || $kind == composite ) ]] || continue
      fi
      echo "checking $kind $exe $sched$mode" >&2
      timeout 45 "$tmp/$exe" "${cmd[@]}" "$sched$mode" "${files[@]}" | case_output >"$tmp/result"
      cmp "$tmp/answer" "$tmp/result"
    done
  done
  echo "$kind matched construction and DuckDB $hash"
done 3<"$tmp/expected"
