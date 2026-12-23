#!/bin/bash
# Independent expected sets and a DuckDB cross-check. Force a positive and
# negative test of the complete four-row advance on all-defined pages.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
cp /inputs/adjacent/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/adjacent.sha256)
for exe in "$@" active-batch; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
while read -r shape key op groups digest <&3; do
  files=("$tmp"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  printf -v paths "'%s'," "${files[@]}"
  case "$op" in
    nn) expr=k; where='k IS NOT NULL'; cmd=(k nn 0 u) ;;
    lt) expr=k; where='k<1'; cmd=(k lt 1 u) ;;
    starts_with) expr="'0x'||hex(s)"; where='s IS NOT NULL'; cmd=(--by s s starts_with : u) ;;
    ne) expr="'0x'||hex(s)"; where="s<>''::BLOB"; cmd=(--by s s ne : u) ;;
    *) exit 2 ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT $expr,count(DISTINCT u)
    FROM read_parquet([${paths%,}]) WHERE $where GROUP BY $key" | sort >"$tmp/answer"
  [[ $(wc -l <"$tmp/answer") == "$groups" && $(sha256sum <"$tmp/answer"|cut -c1-64) == "$digest" ]]
  for sched in '' + '^'; do
    for exe in "$@" active-batch; do
      echo "$shape $key $op $sched#d $exe" >&2
      code=0
      timeout 35 "$tmp/$exe" "${cmd[@]}" "$sched#d" "${files[@]}" >"$tmp/out" || code=$?
      # The serial loop uses the shared pair set directly, so it must
      # return the exact answer even with this parallel-only detector.
      if [[ $exe == active-batch && $shape == spans && -n $sched ]]; then
        [[ $code == 2 && ! -s $tmp/out ]] || { echo "missed batch $code"; exit 1; }
      else
        [[ $code == 0 ]]
        sort -s -C -t, -k2,2nr "$tmp/out"
        sort "$tmp/out" | cmp "$tmp/answer" -
      fi
    done
  done
  echo "$shape $key $op $groups groups in three schedules matched $digest"
done 3<"$tmp/expected"
