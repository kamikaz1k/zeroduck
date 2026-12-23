#!/bin/bash
set -euo pipefail
cd /bench/real
export LC_ALL=C
reader=/bench/v29
sampler=/bench/profile29
if [[ ${1:-} == after ]]; then reader=/bench/v30; sampler=/bench/profile30; fi
sha256sum "$reader" "$sampler" >&2
profile() {
  local name=$1
  shift
  "$reader" "$@" >/tmp/reference
  : >/tmp/pcs
  for trial in {1..8}; do
    "$sampler" "$@" >/tmp/out 2>>/tmp/pcs
    cmp /tmp/reference /tmp/out
  done
  od -An -tu8 -w8 -v /tmp/pcs | sort -n | uniq -c | awk -v key="$name" '{print key","$2","$1}'
  echo "$name $(wc -c </tmp/pcs) bytes sampled" >&2
}
echo case,pc,samples
for col in URL Title; do
  profile "$col" --by "$col" --and EventDate ge '15887&lt15918' --and DontCountHits eq 0 --and IsRefresh eq 0 --and "$col" ne : CounterID eq 62 '*' '+#10' hits/*.parquet
done
for shape in hot spread dict many; do
  for cutoff in 90 10; do
    profile "$shape-$cutoff" --by k --and k ne : gate lt "$cutoff" '*' '+#1' filtered/"$shape"-*.parquet
  done
done
