#!/bin/bash
# Verify every selected key and count on complete shards, including boundary ties.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
for exe in "$@"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
for item in ${CASES:-original37 original38 top100 report-Q9-100 report-Q11-100 report-Q14-100 report-Q15-100}; do
  scan_setup "$item"
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  original=${args[mode]}
  [[ $original =~ ^\+#[cd]?10$ && $sql == *'LIMIT 10'* ]]
  # The last retained count must be strictly smaller than any cutoff.
  cap=4096
  oracle=${sql/LIMIT 10/LIMIT $cap}
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $oracle" >"$tmp/oracle"
  test -s "$tmp/oracle"
  echo "$item $(wc -l <"$tmp/oracle") oracle rows"
  for k in ${LIMITS:-1 10 63 64 65}; do
    if [[ $original == '+#c10' && $k -gt 64 ]]; then continue; fi
    for sched in + '^'; do
      args[mode]="$sched${original:1:${#original}-3}$k"
      for exe in "$@"; do
        timeout 120 "$tmp/$exe" "${args[@]}" >"$tmp/out"
        awk -v k="$k" -v cap="$cap" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out" || {
          echo "mismatch $item $exe ${args[mode]}" >&2
          exit 1
        }
      done
    done
    awk -F, -v k="$k" -v query="$item" '
      NR==k {cut=$NF}
      NR>=k && $NF==cut {m++}
      END {print query, k, "matched both schedules, additional cutoff ties", m-1}' "$tmp/oracle"
  done
done
