#!/bin/bash
# Compare the complete result, including zero counts and composite ties.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
cp /inputs/direct/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/direct.sha256)
for exe in "$@" stream-detect stream-zero; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
while read -r shape op kind hash <&3; do
  files=("$tmp"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  from="FROM read_parquet('$tmp/$shape-*.parquet') WHERE s IS NOT NULL"
  if [[ $op == ne ]]; then from+=" AND s<>''::BLOB"; fi
  cmd=(--by s s "$op" : n)
  case $kind in
    scalar) cmd=(s "$op" : %); mode=@; sql="SELECT count(DISTINCT s) $from" ;;
    counts) cmd[5]='*'; mode='#'; sql="SELECT '0x'||hex(s),count(*) $from GROUP BY s" ;;
    distinct) mode='#d'; sql="SELECT '0x'||hex(s),count(DISTINCT n) $from GROUP BY s" ;;
    composite) mode='#c64'; sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) $from GROUP BY s,n" ;;
    *) exit 2 ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/answer"
  [[ $(sha256sum <"$tmp/answer"|cut -c1-64) == "$hash" ]]
  for sched in '' + '^'; do
    for exe in "$@" stream-detect stream-zero; do
      echo "$shape $op $sched$mode $exe" >&2
      status=0
      timeout 35 "$tmp/$exe" "${cmd[@]}" "$sched$mode" "${files[@]}" >"$tmp/out" || status=$?
      hit=0
      if [[ $op == ne && ( $mode == '#d' || $mode == '#c64' ) &&
            ( $shape == plain || $shape == mixed || $shape == dense ) ]]; then
        if [[ $exe == stream-detect || ( $exe == stream-zero && $shape != dense ) ]]; then hit=1; fi
      fi
      if ((hit)); then
        [[ $status == 2 && ! -s $tmp/out ]] || { echo "missed route, got $status"; exit 1; }
      else
        [[ $status == 0 ]] || { echo "unexpected exit $status"; exit 1; }
        if [[ $mode == '#c64' ]]; then
          sort -s -C -t, -k3,3nr "$tmp/out"
        elif [[ $mode != @ ]]; then
          sort -s -C -t, -k2,2nr "$tmp/out"
        fi
        sort "$tmp/out" | cmp "$tmp/answer" -
      fi
    done
  done
  echo "$shape $op $kind matched construction, DuckDB and both detectors $hash"
done 3<"$tmp/expected"
for bad in "$tmp"/damaged-*.parquet; do
  for exe in "$@"; do
    for mode in '#c64' '#d'; do
      for sched in '' + '^'; do
        status=0
        timeout 35 "$tmp/$exe" --by s s ne : n "$sched$mode" "$tmp"/plain-*.parquet "$bad" >"$tmp/out" || status=$?
        [[ $status == 2 && ! -s $tmp/out ]]
      done
    done
  done
  echo "${bad##*/} invalid length rejected without partial output"
done
