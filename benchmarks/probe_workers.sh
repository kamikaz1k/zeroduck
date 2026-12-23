#!/bin/bash
set -euo pipefail
cd /bench/join-tests/scale
for case in random256 random32768 random131072 ordered131072 hot131072 miss131072; do
  n=${case//[a-z]/}
  args=("d$n.parquet" dk nn 0 fk lt 262144 amount '+#' "$case"-*.parquet)
  /bench/reduced "${args[@]}" >/tmp/reference
  : >/tmp/pc
  for trial in {1..8}; do
    /bench/"$1" "${args[@]}" >/tmp/actual 2>>/tmp/pc
    cmp /tmp/reference /tmp/actual
  done
  echo "$case"
  od -An -v -tu8 -w8 /tmp/pc
done
