#!/bin/bash
# Check actual capacities without timing incomplete output or relying on hash distribution.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
[[ $# -ge 1 ]]
mkdir -p /tmp/holdout/large-keys
cp /inputs/large-keys/chunk-*.parquet /tmp/holdout/large-keys/
(cd /tmp/holdout/large-keys && sha256sum -c --quiet /inputs/large-keys.sha256)
for reader in "$@"; do cp /binset/"$reader" "$tmp/"; done
sha256sum ./duckdb "$tmp"/*
reject() {
  local code=0
  timeout 120 "$@" >"$tmp/out" || code=$?
  if [[ $code != 2 || -s $tmp/out ]]; then
    echo "capacity violation, exit $code, stdout $(wc -c <"$tmp/out") bytes" >&2
    exit 1
  fi
}
for n in ${SCALES:-4 12 17 27 28}; do
  for task in exact group; do
    scan_setup "large-$n-$task"
    if [[ $task == exact ]]; then
      echo "$((n*(1<<20)+10))" >"$tmp/known"
    else
      for ((i=9;i>=0;i--)); do printf '0x686561642D3%d,%d\n' "$i" "$(((i+2)*n))"; done >"$tmp/known"
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $sql" >"$tmp/duck"
    cmp "$tmp/known" "$tmp/duck"
    echo "large-$n-$task DuckDB and construction matched $(sha256sum <"$tmp/known")"
    for exe in "$@"; do
      for schedule in ${SCHEDULES:-+ ^}; do
        if [[ $task == exact ]]; then
          cmd=(k ne : '%' "$schedule@")
        else
          cmd=(--by k k ne : '*' "$schedule#10")
        fi
        if ((n==28)); then
          reject "$tmp/$exe" "${cmd[@]}" "${files[@]}"
          echo "large-$n-$task $schedule $exe rejected full record arena cleanly"
          continue
        fi
        timeout 120 "$tmp/$exe" "${cmd[@]}" "${files[@]}" >"$tmp/out" || {
          echo "$exe large-$n-$task $schedule failed" >&2
          exit 1
        }
        cmp "$tmp/known" "$tmp/out"
        echo "large-$n-$task $schedule $exe matched"
        if [[ $task == group && $n == 17 ]]; then
          reject "$tmp/$exe" --by k k ne : '*' "$schedule#65" "${files[@]}"
          reject "$tmp/$exe" --by k k ne : '*' "$schedule#" "${files[@]}"
          echo "large-$n full sort $schedule $exe rejected both ranking overflows cleanly"
        fi
      done
    done
  done
done
