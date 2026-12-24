#!/bin/bash
# Full reproduction on the benchmark host. Never overwrite saved profiles.
set -euo pipefail
cd "$(dirname "$0")/../.."
tools=${1:-.build/trace-tools}
out=$(mktemp -d .build/footprint.XXXXXXXX)
echo "Results in $out"
mkdir -p .build/vm-input "$out/raw"
stage=$(mktemp -d .build/vm-input/count.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
chmod 755 "$stage"
cp "$tools"/{qemu-plugin.h,qemu-bin.tar} "$stage"
# These archived instruction profiles belong to the bounded reader.
bash tests/sql/layout.sh --stages >"$out/layout.log"
cp .build/join-bounded "$stage/reader"
mkdir "$stage/fixtures"
.venv/bin/python benchmarks/sql/joins/fixtures.py "$stage/fixtures" >"$out/fixtures.sha256"
cmp "$out/fixtures.sha256" benchmarks/results/sql-joins/repeat/fixtures.sha256
benchmarks/vm/guests.sh apple bash /scripts/footprint/guest.sh "/inputs/${stage##*/}" \
   >"$out/trace.tar.gz" 2>"$out/trace.log"
tar -C "$out/raw" -xzf "$out/trace.tar.gz"
.venv/bin/python benchmarks/footprint/report.py --capture "$out/raw" --out "$out/results"
