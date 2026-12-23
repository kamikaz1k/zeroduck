#!/bin/bash
# V1 only. Collect diagnostics separately from elapsed-time measurements.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
cp "/binset/${PROFILE:-pages-v32}" "$tmp/worker"
sha256sum ./duckdb /binset/v32 "$tmp/worker" >&2
echo 'case,round,clock,hz,pid,pc,matched,keys,conflicts,reserved,user,sys,span,rows,left,minor,major,stage,pages,size,sum,present,type,encoding'
for item in ${CASES:-original37 original38}; do
  scan_setup "$item"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  /binset/v32 "${args[@]}" >"$tmp/answer"
  cmp "$tmp/answer" "$tmp/oracle"
  for ((i=0;i<=${ROUNDS:-5};i++)); do
    "$tmp/worker" "${args[@]}" >"$tmp/answer" 2>"$tmp/log"
    cmp "$tmp/answer" "$tmp/oracle"
    [[ $(($(wc -c <"$tmp/log") % 208)) == 0 ]]
    od -An -tu4 -w208 -v "$tmp/log" | awk -v name="$item" -v r="$i" '
      function u64(i) {return $(i+1)*4294967296+$i}
      BEGIN{OFS=","; OFMT="%.0f"}
      {pc=(u64(7)-4194424)/4
       print name,r,u64(1),u64(3),u64(5),pc,$9,$11,$13,$15,
         u64(17)*1000000+u64(19),u64(21)*1000000+u64(23),
         (pc==8858||pc==8876?u64(43)-u64(25):0),$29,$31,
         u64(33),u64(35),$37,$39,$41,$45,$47,$49,$51}'
  done
  echo "$item $(sha256sum <"$tmp/oracle")" >&2
done
