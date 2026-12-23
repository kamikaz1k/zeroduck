#!/bin/bash
# Run in the Linux ARM64 sandbox. Time the uninstrumented loops with rusage at exit.
set -euo pipefail
cd /bench/real
export LC_ALL=C
case_run() {
  local query=$1
  shift
  /bench/${USAGE_READER:-usage} "$@" "${paths[@]}" >/tmp/result 2>/tmp/resources
  /bench/${PROBE_READER:-probed} "$@" "${paths[@]}" >/tmp/profile 2>/tmp/probes
  cmp <(sort /tmp/result) <(sort /tmp/profile)
  echo "$query $scale $mode" >&2
  sha256sum /tmp/result >&2
  [[ $(wc -c </tmp/probes) == 5248 && $(wc -c </tmp/resources) == 1152 ]]
  paste -d' ' <(od -An -tu8 -w144 -v /tmp/resources) <(od -An -tu8 -w656 -v /tmp/probes) |
    awk -v id="$query,$scale,$mode" '{if(NF!=100)exit 1; printf "%s",id; for(i=1;i<=100;i++)printf ",%s",$i; print ""}'
}
for scale in 8 100; do
  paths=(hits/[0-7].parquet)
  if ((scale==100)); then paths=(hits/*.parquet); fi
  for mode in +; do
    case_run Q5 UserID nn 0 % "${mode}@"
    case_run Q6 SearchPhrase starts_with : % "${mode}@"
    case_run Q9 RegionID nn 0 UserID "${mode}#d10"
    case_run Q11 --by MobilePhoneModel MobilePhoneModel ne : UserID "${mode}#d10"
    case_run Q14 --by SearchPhrase SearchPhrase ne : UserID "${mode}#d10"
  done
done
