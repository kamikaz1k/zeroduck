#!/bin/bash
# Count borrowed pages in separate untimed processes.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(shared-one share-meter shared-soon)
for exe in "${readers[@]}" v47; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/* >&2
echo 'case,reader,schedule,round,helpers,active,pages,rows,subtotal'
for key in check-{pages,visitors,minor,country,language,source,os} report-Q{11,14,15}-{8,100}; do
  if [[ $key == check-* ]]; then alternate_setup "$key"; else scan_setup "$key"; fi
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  [[ ${args[mode]} == '+#'* && $rank_field != 0 ]]
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  "$tmp/v47" "${args[@]}" >"$tmp/base"
  canonicalize_rank "$tmp/ref"
  canonicalize_rank "$tmp/base"
  cmp "$tmp/ref" "$tmp/base"
  echo "$key $(sha256sum <"$tmp/ref")" >&2
  for sched in + '^'; do
    args[mode]="$sched${args[mode]:1}"
    for ((step=1;step<=${REPEATS:-4};step++)); do
      for ((i=0;i<3;i++)); do
        exe=${readers[(i+step-1)%3]}
        timeout 110 "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
        canonicalize_rank "$tmp/out"
        cmp "$tmp/out" "$tmp/ref"
        size=$(wc -c <"$tmp/trace")
        ((size%24==0))
        printf '%s,%s,%s,%s,' "$key" "$exe" "$sched" "$step"
        od -An -v -tu8 -w24 "$tmp/trace" | awk -v size="$size" '
          NF!=3 || $1>$2 || $2<$3 || ($1==0 && $2!=0) {bad=1}
          {active+=($1!=0); pages+=$1; rows+=$2; subtotal+=$3}
          END {
            if (bad || NR*24!=size) exit 1
            printf "%d,%d,%d,%d,%d\n",NR,active,pages,rows,subtotal
          }'
      done
    done
  done
done
