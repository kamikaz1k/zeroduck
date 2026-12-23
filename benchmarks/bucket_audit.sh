#!/bin/bash
# Untimed, separate from the uninstrumented reader. Confirm which paths ran.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /bench/query-tests
sha256sum /bench/table /bench/bucket-audit >&2
echo 'case,cutoff,proof_retry,capacity_retry,mask,ordinal,reserved_bytes'
audit() {
  local name=$1 limit=$2
  shift 2
  timeout 300 /bench/bucket-audit --by "$col" "$col" starts_with : '*a' "+#$limit" "$@" >/tmp/answer 2>/tmp/stats
  od -An -tu8 -w48 -v /tmp/stats | awk -v n="$name" 'BEGIN{OFS=","}NF!=6{exit 1}{print n,$1,$2,$3,$4,$5,$6-132*1024*1024}'
  sort -s -t, -k2,2nr -C /tmp/answer
}
col=w
audit bound 1 bound.parquet
[[ $(cat /tmp/answer) == 0x61,3 && $(wc -c </tmp/stats) == 96 ]]
audit retry 1 retry.parquet
[[ $(cat /tmp/answer) == 0x6F6D69747465642D77696E6E6572,4 && $(wc -c </tmp/stats) == 480 ]]
if [[ ${1:-all} == all ]]; then
  cd /bench/real
  col=URL
  audit urls 10 hits/[0-9].parquet hits/[0-9][0-9].parquet
  [[ $(wc -c </tmp/stats) == 96 ]]
  sha256sum /tmp/answer >&2
  [[ $(sha256sum /tmp/answer | cut -d' ' -f1) == c532e72f6491200c4010a425df58b2bdbe53b796f52d621ddd737135008ba8dc ]]
fi
