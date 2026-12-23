#!/bin/bash
# Compare the full multiset, including the long tail below the ranked output.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d ./pair-check.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
(($#))
for reader in "$@"; do cp "/binset/$reader" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb >&2
sortkeys() { sort --parallel=4 -S 192M -T "$tmp"; }
echo case,groups,sum_of_counts,sha256
for scale in ${SCALES:-8 100}; do
  for item in ${REPORTS:-Q9 Q11 Q14}; do
    scan_setup "report-$item-$scale"
    case $item in
      Q9) key=RegionID; projection=RegionID; predicate='RegionID IS NOT NULL' ;;
      Q11|Q14) key=${args[1]}; projection="'0x'||hex(${args[1]})"; predicate="${args[1]}<>''" ;;
      *) exit 2 ;;
    esac
    printf -v input "'%s'," "${files[@]}"
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB';
      SELECT $projection,count(DISTINCT UserID)
      FROM read_parquet([${input%,}],binary_as_string=true)
      WHERE $predicate GROUP BY $key" | sortkeys >"$tmp/oracle"
    test -s "$tmp/oracle"
    for reader in "$@"; do
      for mode in '+#d' '^#d'; do
        echo "$item $scale $reader $mode" >&2
        timeout 300 "$tmp/$reader" "${args[@]/+#d10/$mode}" | sortkeys | cmp "$tmp/oracle" -
      done
    done
    awk -F, -v id="$item-$scale" '{n+=$2} END {printf "%s,%d,%d,",id,NR,n}' "$tmp/oracle"
    sha256sum <"$tmp/oracle" | cut -d' ' -f1
  done
done
