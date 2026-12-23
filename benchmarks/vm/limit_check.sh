#!/bin/bash
# The test image moves the two append guards below the small fixture sizes.
set -euo pipefail
export LC_ALL=C
cd /bench/query-tests/rank-ties
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
reader=/bench/runtime-bin/${1:-compact-limit}
sha256sum "$reader"
reject() {
  local code=0
  timeout 30 "$reader" "$@" >"$tmp/out" || code=$?
  [[ $code == 2 && ! -s $tmp/out ]] || {
    echo "expected a clean capacity rejection, received status $code for $*" >&2
    exit 1
  }
}
for sched in '' + '^'; do
  small=(small-{0,1,2,0}.parquet)
  large=(ties-{0,1,2,0}.parquet)
  # The first query appends 23 non-null records below the test bound of 32.
  timeout 30 "$reader" --by s s ne : '*' "${sched}#65" "${small[@]}" >"$tmp/out"
  [[ $(wc -l <"$tmp/out") == 23 ]]
  diff <(sort small-count.csv) <(sort "$tmp/out")
  # The 33rd regular key is rejected before the array write.
  reject --by s s ne : '*' "${sched}#65" "${large[@]}"
  reject --by s s ne : n "${sched}#d65" "${large[@]}"
  # The independent predicate permits the empty key and the NULL group.
  # The 24 regular keys fit. Only the final NULL append hits the second guard.
  reject --by s p gt 0 '*' "${sched}#65" "${small[@]}"
  # The fixed-size top-K path has its own storage and must not be rejected.
  timeout 30 "$reader" --by s p gt 0 '*' "${sched}#64" "${small[@]}" >"$tmp/out"
  diff <(sort small-nullable.csv) <(sort "$tmp/out")
  echo "${sched:-serial} both complete answers matched and all three capacity checks rejected"
done
