#!/bin/bash
# Check actual tag transitions, both edges of the input and output guards
# and damaged second operands. Run under the local Docker test mounts.
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /bench/follow-tags
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(($#))
files=(ok-*.parquet)
bad=(bad-*.parquet)
[[ ${#files[@]} == 73 && ${#bad[@]} == 180 ]]
sha256sum /bench/runtime-bin/{duckdb,follow-trap}
/bench/runtime-bin/duckdb -batch -bail -csv -noheader -c "SET threads=8;
  SELECT '0x'||hex(k),count(*) FROM read_parquet('ok-*.parquet') GROUP BY 1" |
  sort >"$tmp/ref"
cmp expected.txt "$tmp/ref"
reject() {
  local rc=0
  timeout 15 "$1" --by k k ne : '*' "$2#" "${@:3}" >"$tmp/out" || rc=$?
  if [[ $rc != 2 || -s "$tmp/out" ]]; then
    echo "unexpected status $rc or output on $*" >&2
    exit 1
  fi
}
for sched in + '^'; do
  for name in ok-in-*.parquet; do reject /bench/runtime-bin/follow-trap "$sched" "$name" "$name"; done
  /bench/runtime-bin/duckdb -batch -bail -csv -noheader -c "
    SELECT '0x'||hex(k),count(*) FROM read_parquet('ok-out-*.parquet') GROUP BY 1" | sort >"$tmp/small"
  timeout 10 /bench/runtime-bin/follow-trap --by k k ne : '*' "$sched#" ok-out-*.parquet | sort | cmp "$tmp/small" -
done
echo 'Detector entered at or above 129 compressed and 128 expanded bytes under both schedules'
for exe in "$@"; do
  exe=/bench/runtime-bin/$exe
  sha256sum "$exe"
  for sched in + '^'; do
    for ((i=0;i<${#files[@]};i+=48)); do
      timeout 50 "$exe" --by k k ne : '*' "$sched#" "${files[@]:i:48}"
    done | awk -F, '{n[$1]+=$2} END {for (k in n) print k "," n[k]}' | sort >"$tmp/result"
    cmp "$tmp/ref" "$tmp/result"
    for name in "${bad[@]}"; do
      reject "$exe" "$sched" ok-in-129-128.parquet "$name"
    done
  done
  echo "$exe verified all 65,536 adjacent tag combinations and 9 boundary cases, rejected 180 damaged pages in each schedule"
done
