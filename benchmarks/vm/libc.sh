#!/bin/bash
# Select existing Debian libc dispatch paths only for these child processes.
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$1
for rt in control apple; do
  for variant in thunderx2t99 thunderxt88; do
    echo "$rt $variant"
    "$g" "$rt" env GLIBC_TUNABLES=glibc.cpu.name=$variant /tmp/streams >"$out/${rt}_$variant-stream.csv"
    "$g" "$rt" env CASES="url:1 title:1 raw:1 url:8 Q37:8" DUCK_ONLY=1 ROUNDS=4 GLIBC_TUNABLES=glibc.cpu.name=$variant \
      bash /scripts/vm/query.sh "$rt" "$variant" 1 >"$out/$rt-$variant-1.csv" 2>"$out/$rt-$variant-1.log"
  done
done
