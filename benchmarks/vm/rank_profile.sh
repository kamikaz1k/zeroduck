#!/bin/bash
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
cp /binset/"${PROFILE:-rank}" "$tmp/probe"
sha256sum "$tmp/probe" /binset/v32 ./duckdb >&2
cases=(original37 original38 Q37 Q38 {many,spread,URL,Title}-{dense,sparse}-{NONE,SNAPPY}-group)
if [[ -n ${CASES:-} ]]; then read -ra cases <<<"$CASES"; fi
echo 'case,round,ticks,hz,pid,pc,matched,keys,conflicts,reserved,us,sys,minflt,majflt'
for item in "${cases[@]}"; do
  scan_setup "$item"
  records=20
  if [[ $item == phrases* ]]; then records=18; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  /binset/v32 "${args[@]}" >"$tmp/result"
  cmp "$tmp/ref" "$tmp/result"
  for ((i=0;i<=${ROUNDS:-5};i++)); do
    "$tmp/probe" "${args[@]}" >"$tmp/result" 2>"$tmp/log"
    cmp "$tmp/ref" "$tmp/result"
    [[ $(wc -c <"$tmp/log") == $((records*208)) ]] || { wc -c "$tmp/log" >&2; exit 1; }
    # Extract one 32-bit lane directly. A duplicated 64-bit counter can
    # exceed awk's exact integer range on a heavily clustered table.
    od -An -tu4 -w208 -v "$tmp/log" | awk -v name="$item" -v r="$i" '
      function u64(i) {return $(i+1)*4294967296+$i}
      BEGIN{OFS=","; OFMT="%.0f"}
      {print name,r,u64(1),u64(3),u64(5),(u64(7)-4194424)/4,$9,$11,$13,$15,
         u64(17)*1000000+u64(19),u64(21)*1000000+u64(23),u64(33),u64(35)}'
  done
  echo "$item $(sha256sum <"$tmp/ref")" >&2
done
