#!/bin/bash
set -euo pipefail
cd /bench
for field in URL Title SearchPhrase; do
  for op in eq ne; do
    args=("$field" "$op" : ResolutionWidth @ real/hits/0.parquet)
    ./control-v14 "${args[@]}" >/tmp/ref
    : >/tmp/pc
    for trial in {1..12}; do
      ./profile-v14 "${args[@]}" >/tmp/out 2>>/tmp/pc
      cmp /tmp/ref /tmp/out
    done
    echo "$field-$op"
    od -An -v -tu8 -w8 /tmp/pc
  done
done
