#!/bin/bash
# The packed set has additional capacity for short scalar values.
# The same reader must still reject full ordinary ranking arenas.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p /tmp/holdout/large-keys
cp /inputs/large-keys/chunk-*.parquet /tmp/holdout/large-keys/
(cd /tmp/holdout/large-keys && sha256sum -c --quiet /inputs/large-keys.sha256)
readers=(quotient-wide quotient-small quotient-spread)
for exe in v47 "${readers[@]}";do cp "/binset/$exe" "$tmp/";done
sha256sum ./duckdb "$tmp"/*
run() {
  local mode=$1 reader=$2 rc=0
  shift 2
  timeout 120 "$tmp/$reader" "$@" "${files[@]}" >"$tmp/out" || rc=$?
  if [[ $mode == reject && $rc == 2 && ! -s "$tmp/out" ]];then
    echo "$reader $sched $n $task full, no partial output"
  elif [[ $mode == match && $rc == 0 ]] && cmp -s "$tmp/known" "$tmp/out";then
    echo "$reader $sched $n $task matched"
  else
    echo "$reader $sched $n $task exit $rc, expected $mode" >&2
    head -2 "$tmp/out" >&2
    exit 1
  fi
}
for n in 27 28;do
  task=exact
  scan_setup "large-$n-$task"
  echo "$((n*(1<<20)+10))" >"$tmp/known"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $sql" >"$tmp/duck"
  cmp "$tmp/known" "$tmp/duck"
  echo "large-$n-$task DuckDB and construction matched $(cat "$tmp/known")"
  for sched in + '^';do
    if ((n==28));then run reject v47 k ne : '%' "$sched@"
    else run match v47 k ne : '%' "$sched@"
    fi
    for exe in "${readers[@]}";do run match "$exe" k ne : '%' "$sched@";done
  done
done
task=group
scan_setup large-28-group
for sched in + '^';do
  for exe in v47 "${readers[@]}";do
    run reject "$exe" --by k k ne : '*' "$sched#10"
  done
done
