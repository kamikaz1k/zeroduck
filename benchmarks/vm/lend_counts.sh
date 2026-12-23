#!/bin/bash
# Each scalar helper emits one fixed-width diagnostic, even if it claims no pages.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(lent-one lend-meter lent-soon)
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/* >&2
echo 'case,reader,schedule,round,distinct,helpers,active,pages,rows,first'
for key in check-original check-titles check-campaign phrases8 phrases100 exact-URL-8 exact-Title-8 exact-Referer-8 exact-MobilePhoneModel-8; do
  if [[ $key == check-* ]]; then alternate_setup "$key"; else scan_setup "$key"; fi
  mode=$(("${#args[@]}"-"${#files[@]}"-1))
  [[ ${args[mode]} == '+@' && ${args[mode-1]} == % ]]
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  n=$(cat "$tmp/ref")
  [[ $n =~ ^[0-9]+$ ]]
  echo "$key $(sha256sum <"$tmp/ref")" >&2
  for sched in + '^'; do
    args[mode]="$sched@"
    for ((step=1;step<=${REPEATS:-4};step++)); do
      for ((i=0;i<3;i++)); do
        exe=${readers[(i+step-1)%3]}
        timeout 90 "$tmp/$exe" "${args[@]}" >"$tmp/out" 2>"$tmp/trace"
        cmp "$tmp/out" "$tmp/ref"
        size=$(wc -c <"$tmp/trace")
        ((size%24==0))
        printf '%s,%s,%s,%s,%s,' "$key" "$exe" "$sched" "$step" "$n"
        od -An -v -tu8 -w24 "$tmp/trace" | awk -v size="$size" -v n="$n" '
          NF!=3 || $1>$2 || $2<$3 || ($1==0 && $2!=0) {bad=1}
          {active+=($1!=0); pages+=$1; rows+=$2; first+=$3}
          END {
            if (bad || NR*24!=size || first>n) exit 1
            printf "%d,%d,%d,%d,%d\n",NR,active,pages,rows,first
          }'
      done
    done
  done
done
