#!/bin/bash
# Apple container replay. Supply an existing Linux ARM64 image with glibc.
# The isolated guest sees only synthetic tasks, data, test code and the ZIP contents.
set -euo pipefail
cd "$(dirname "$0")/../.."
source benchmarks/remote_stream/env.sh
: "${ZD_TEST_IMAGE:?Set ZD_TEST_IMAGE to a cached ARM64 Debian image}"
base="$PWD/.build/vm-input"
runtime=scatter-runtime/cpython-3.13.16-linux-aarch64-gnu
stage=$(mktemp -d "$base/sg-proof.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
mkdir -p .build/scatter
out=$(mktemp -d "$PWD/.build/scatter/isolated.XXXXXXXX")
echo "$out"
.venv/bin/python -B benchmarks/scatter/fixtures.py "$stage"
python3 -B -S benchmarks/scatter/package.py "$out/staged" --zip "$out/worker-arm64.zip"
unzip -q "$out/worker-arm64.zip" -d "$out/package"
test -x "$out/package/partial"
mkdir "$out/checks"
cp benchmarks/scatter/isolation.py "$out/checks/"
container exec zerolang-parquet env PYTHONPATH=/scripts/movielens:/scripts/remote_stream \
  "/inputs/$runtime/bin/python3.13" -B -S /scripts/scatter/isolation.py capture \
  "/inputs/$(basename "$stage")/first" > "$out/checks/tasks.json"
container run --progress none --cpus 1 --memory 768m --rm --platform linux/arm64 \
  --network none --cap-drop ALL --user 65534:65534 \
  -v "$out/package:/opt/worker:ro" -v "$base/$runtime:/opt/python:ro" \
  -v "$stage/first/data:/source:ro" -v "$out/checks:/checks:ro" \
  "$ZD_TEST_IMAGE" /opt/python/bin/python3.13 -B -S /checks/isolation.py \
  replay /opt/worker /source /checks/tasks.json > "$out/result.json"
echo "Replayed 13 tasks through both entry points. Evidence in $out/result.json."
