#!/bin/bash
# Single byte group key and a distinct integer measure. No masked helpers.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/first-count "$tmp/"
sha256sum ./duckdb "$tmp/first-count" >&2
echo case,repeat,worker,attempts,installed,matched,logged
for item in degree-single degree-paired degree-unique degree-common \
            distinct-one distinct-sparse distinct-hot distinct-wide \
            report-Q11-8 report-Q14-8 report-Q11-100 report-Q14-100; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  canonicalize_rank "$tmp/ref"
  echo "$item $(sha256sum <"$tmp/ref")" >&2
  for ((r=1;r<=3;r++)); do
    timeout 120 "$tmp/first-count" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
    canonicalize_rank "$tmp/out"
    cmp "$tmp/ref" "$tmp/out"
    # A second trip through the barrier after local reduction must
    # see exactly the same four producer counters.
    if [[ $(wc -c <"$tmp/trace") == 512 ]]; then
      tail -c 256 "$tmp/trace" | cmp -n 256 - "$tmp/trace"
    else
      [[ $(wc -c <"$tmp/trace") == 256 ]]
    fi
    od -tu8 -N256 -An -w32 -v "$tmp/trace" | awk -v prefix="$item,$r" '
      NF!=4 || $2+$3+$4>$1 { bad=1 }
      { print prefix "," NR-1 "," $1 "," $2 "," $3 "," $4 }
      END { if (bad || NR!=8) exit 1 }'
  done
done
