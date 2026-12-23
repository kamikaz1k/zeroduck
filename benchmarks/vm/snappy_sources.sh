#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
dir=.build/vm-input/snappy
mkdir -p "$dir"
cd "$dir"
for f in LICENSE snappy-internal.h snappy-sinksource.cc snappy-sinksource.h snappy-stubs-internal.cc snappy-stubs-internal.h snappy-stubs-public.h snappy.cc snappy.h snappy_version.hpp; do
  curl --fail --silent --show-error --location --retry 2 --max-time 30 "https://raw.githubusercontent.com/duckdb/duckdb/v2.0.1/third_party/snappy/$f" -o "$f"
done
shasum -a 256 -c ../../../benchmarks/results/vm/snappy.sha256
