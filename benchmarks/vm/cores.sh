#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$1
for rt in apple control; do
  "$g" "$rt" bash -ec 'gcc -O2 -Wall -Werror -D_GNU_SOURCE /scripts/vm/core.c -o /tmp/core; sha256sum /tmp/core >&2; echo cpu,round,load,ns; for i in {0..7}; do taskset -c "$i" /tmp/core; done' >"$out/$rt-cores.csv" 2>"$out/$rt-cores.log"
  "$g" "$rt" env ROUNDS=3 CASES='url:1' DUCK_ONLY=1 bash -ec 'for i in {0..7}; do taskset -c "$i" bash /scripts/vm/query.sh "$1" pinned "$i"; done' _ "$rt" 2>"$out/$rt-pinned.log" | awk 'NR==1 || $1 !~ /^rt,/' >"$out/$rt-pinned.csv"
done
