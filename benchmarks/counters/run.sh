#!/bin/bash
set -euo pipefail
cd /bench/real
echo workload,reader,attempts,retries,successful_updates
profile() {
  local name=$1 col=$2 mode=$3
  shift 3
  for reader in direct batched; do
    /bench/$reader-counter --by "$col" "$col" ne : '*' "$mode" "$@" >/tmp/$reader 2>/tmp/counts
    od -An -v -tu8 -w16 /tmp/counts | awk -v key="$name,$reader" '
      NF!=2 {exit 1}
      {a+=$1;r+=$2}
      END {if(a<=r) exit 1; printf "%s,%.0f,%.0f,%.0f\n",key,a,r,a-r}'
  done
  cmp /tmp/direct /tmp/batched
}
for dist in spread hot; do
  for sharing in 0 1; do
    profile "$dist-$sharing" k '+#1' skew/$dist-$sharing-*.parquet
  done
done
profile model MobilePhoneModel '+#10' hits/[0-7].parquet
profile phrase SearchPhrase '^#10' hits/[0-7].parquet
