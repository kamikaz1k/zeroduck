#!/bin/bash
# Fixed, independent analytical queries. Save exact result hashes and counts.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do
  [[ $exe =~ ^[A-Za-z0-9-]+$ ]]
  cp "/binset/$exe" "$tmp/"
  echo "reader $exe $(sha256sum <"$tmp/$exe" | cut -d' ' -f1)"
done
echo "duckdb $(sha256sum < ./duckdb | cut -d' ' -f1)"
sha256sum "$ORIGINAL"/{92..99}.parquet
issues=0
verify_output() {
  if ((rank_field)); then
    (set -e; canonicalize_rank "$1")
  else
    [[ $(wc -l <"$1") == 1 ]]
    grep -Eq '^[0-9]+$' "$1"
  fi
}
for item in check-{os,agent,language,source,visitors,country,minor,pages,original,titles,campaign,ip,referer,prefix}; do
  alternate_setup "$item"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  original=${args[mode]}
  if ! ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $sql" >"$tmp/duck"; then
    echo "FAIL $item DuckDB"
    issues=$((issues+1))
    continue
  fi
  verify_output "$tmp/duck"
  if ((rank_field)) && [[ $rank_rows == 10 ]]; then
    oracle=${sql/LIMIT 10/LIMIT 11}
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $oracle" >"$tmp/cutoff"
    if ! awk -F, 'NR==10 {cut=$NF} END {exit !(NR==11 && cut>$NF)}' "$tmp/cutoff"; then
      echo "FAIL $item cutoff tie or short output"
      issues=$((issues+1))
    fi
  fi
  echo "oracle $item $(sha256sum <"$tmp/duck" | cut -d' ' -f1) $(wc -l <"$tmp/duck")"
  for exe in "$@"; do
    for sched in + '^'; do
      args[mode]="$sched${original:1}"
      if timeout 120 "$tmp/$exe" "${args[@]}" >"$tmp/out"; then
        verify_output "$tmp/out"
        if cmp -s "$tmp/out" "$tmp/duck"; then
          echo "ok $item $exe $sched"
        else
          echo "FAIL $item $exe $sched mismatch $(sha256sum <"$tmp/out")"
          issues=$((issues+1))
        fi
      else
        echo "FAIL $item $exe $sched status $?"
        issues=$((issues+1))
      fi
    done
  done
done
echo "issues $issues"
((issues==0))
