#!/bin/bash
set -euo pipefail
cd /bench/join-tests/scale
for case in random256 random32768 random131072 ordered131072 hot131072 miss131072; do
  for w in 1 8; do
    mode='#'
    if [[ $w == 8 ]]; then mode='+#'; fi
    n=${case//[a-z]/}
    args=("d$n.parquet" dk nn 0 fk lt 262144 amount "$mode" "$case"-*.parquet)
    /bench/join "${args[@]}" >/tmp/reference
    : >/tmp/pc
    for trial in {1..8}; do
      /bench/profile-join "${args[@]}" >/tmp/actual 2>>/tmp/pc
      cmp /tmp/reference /tmp/actual
    done
    echo "$case-$w"
    od -An -v -tu8 -w8 /tmp/pc
  done
done
