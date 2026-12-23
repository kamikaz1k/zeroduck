#!/bin/bash
# Force disagreement after the first partition establishes the base.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
normal=${1:-log-tight}
reject=${2:-log-reject}
cp "/binset/$normal" "/binset/$reject" "$tmp/"
sha256sum ./duckdb "$tmp"/*
for item in report-Q9-8 report-Q11-8 report-Q14-8 pairs-shuffled; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; fi
  index=$(("${#args[@]}"-"${#files[@]}"-1))
  for sched in + '^'; do
    args[index]="$sched${args[index]:1}"
    timeout 45 "$tmp/$normal" "${args[@]}" >"$tmp/out"
    if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
    cmp "$tmp/oracle" "$tmp/out"
    code=0
    timeout 45 "$tmp/$reject" "${args[@]}" >"$tmp/out" || code=$?
    [[ $code == 2 && ! -s "$tmp/out" ]] ||
        { echo "missing base check $item $sched $code"; exit 1; }
    echo "$item $sched matched, inconsistent base rejected $(sha256sum <"$tmp/oracle")"
  done
done
