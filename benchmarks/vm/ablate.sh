#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$1
for rt in apple control; do
  for v in ram codecs; do
    if [[ $v == ram ]];then cases='url:1 url:8 taxi:1 taxi:8 url-group:8'
    else cases='raw:1 url:1 title:1 url-group:8 title-group:8'
    fi
    echo "$rt $v"
    "$g" "$rt" env CASES="$cases" ROUNDS=5 DUCK_ONLY=1 bash /scripts/vm/query.sh "$rt" "$v" 1 >"$out/$rt-$v-1.csv" 2>"$out/$rt-$v-1.log"
  done
done
