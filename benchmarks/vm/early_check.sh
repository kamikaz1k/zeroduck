#!/bin/bash
# Plain batches repeat one key seven times before the next. The first
# batch sees empty slots, but later probes must find the earlier inserts.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/gather/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/gather.sha256)
readers=(v47 early-{slot,relax,verify,clash,same})
for exe in "${readers[@]}" early-{wrong,stale}; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/{v47,early-*,expected}
checked=0 probes=0
for sched in '' + '^'; do
  for task in exact top composite; do
    case $task in
      exact) args=(s ne : % "$sched@"); query="count(DISTINCT s)"; group= ;;
      top) args=(--by s s ne : '*' "$sched#10"); query="'0x'||hex(s),count(*)"; group="GROUP BY s" ;;
      composite) args=(--by s s ne : n "$sched#c64"); query="coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)"; group="GROUP BY s,n" ;;
    esac
    for n in 0 2 8 14 16 18 32 48 64 256; do
      file="$tmp/dense-$n.parquet"
      ./duckdb -batch -bail -csv -noheader -c "SET threads=2; SELECT $query FROM read_parquet('$file') WHERE s<>''::BLOB $group" | sort >"$tmp/answer"
      for exe in "${readers[@]}" early-stale early-wrong; do
        status=0
        timeout 20 "$tmp/$exe" "${args[@]}" "$file" >"$tmp/out" || status=$?
        if [[ $exe == early-stale && $n -gt 0 || $exe == early-wrong && $n -gt 16 ]]; then
          [[ $status == 2 && ! -s $tmp/out ]] || { echo "$task $sched $n $exe missed witness, status $status"; exit 1; }
          ((++probes))
        else
          [[ $status == 0 ]] && sort "$tmp/out" | cmp -s "$tmp/answer" - || {
            echo "$task $sched $n $exe mismatch $status"; head -2 "$tmp/out"; exit 1; }
          ((++checked))
        fi
      done
    done
    echo "checked $task $sched against DuckDB with both queue witnesses"
  done
done
echo "$checked full matches and $probes early exits on empty to full or deliberately wrong slots"
