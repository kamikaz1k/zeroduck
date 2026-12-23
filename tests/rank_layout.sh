#!/bin/bash
# Freeze the diagnostic and trial checks against the v32 source.
set -euo pipefail
cd "$(dirname "$0")/.."
d=.build/rank
mkdir -p "$d"
pack() { .tools/zero pack --file "$1.hex" --out "$d/$2" --executable >/dev/null; }
pack experiments/snappy-bytes v32
for n in group-{word,wide,tag,tag-eq,8m,16m,local} mix-{8m,16m,32m,local}; do pack "experiments/$n" "$n"; done
for n in rank-{v32,tag,8m,mix,local}; do pack "benchmarks/$n" "$n"; done
.venv/bin/python tests/check_rank.py "$d"/{v32,rank-v32,group-tag,rank-tag,group-8m,rank-8m,mix-8m,rank-mix,mix-local,rank-local}
.venv/bin/python tests/check_banks.py "$d"/{v32,group-8m,group-16m,mix-8m,mix-16m,mix-32m,group-local,mix-local}
