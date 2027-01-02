#!/bin/bash
# Reuses the persistent Apple guest. No VM creation, Docker or object storage.
set -euo pipefail
cd "$(dirname "$0")/../.."
mode=full
if [[ $# == 1 && $1 == --smoke ]]; then mode=smoke; elif (( $# )); then exit 2; fi
mkdir -p .build/vm-input .build/single-node
archive=.build/single-node/iceblood-0.5.0-linux-arm64.tar.gz
if [[ ! -f $archive ]]; then
  curl -fLsS --retry 2 https://github.com/nicosuave/iceblood/releases/download/v0.5.0/iceblood-0.5.0-linux-arm64.tar.gz -o "$archive"
fi
echo "cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d  $archive" | shasum -a 256 -c -
stage=$(mktemp -d .build/vm-input/zd-node.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
out=$(mktemp -d .build/single-node/run.XXXXXXXX)
echo "Recording to $out"
chmod 755 "$stage"
mkdir "$stage/bin" "$stage/engine" "$stage/joins"
bash engine/sql/native/build.sh
cp bin/zeroduck "$stage/bin/"
cp examples/orders.parquet "$stage/"
cp engine/repl.sh "$stage/engine/"
tar -xzf "$archive" -C "$stage" iceblood LICENSE THIRD_PARTY_NOTICES.md
.venv/bin/python -B benchmarks/sql/joins/fixtures.py "$stage/joins" > "$stage/joins.sha256"
cmp "$stage/joins.sha256" benchmarks/results/sql-joins/timings/fixtures.sha256
(cd benchmarks/single_node && ../../.venv/bin/python -B -c '
from audit import IMAGES, NATIVE
print(NATIVE, " bin/zeroduck")
for engine,name in (("duck","duckdb"),("ice","iceblood")):
    print(IMAGES[engine], " "+name)
') > "$stage/release.sha256"
container exec zerolang-parquet bash /scripts/single_node/guest.sh "/inputs/$(basename "$stage")" "$mode" |
  tar -C "$out" -xf -
if [[ $mode == smoke ]]; then
  .venv/bin/python -B benchmarks/single_node/decode.py "$out/smoke-open.jsonl" > "$out/verified.jsonl"
  echo 'Smoke checks complete. No history changes.'
else
  .venv/bin/python -B benchmarks/single_node/report.py --record "$out"
fi
