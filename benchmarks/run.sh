#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
.tools/zero pack --file engine/scan.hex --out .build/scan --executable >&2
.tools/zero pack --file engine/orders.hex --out .build/orders --executable >&2
driver=trials.sh
if [[ ${LAYOUT:-mixed} == dictionary ]]; then driver=dictionary.sh; fi
if [[ ${LAYOUT:-mixed} == orders || ${LAYOUT:-mixed} == orders_nullable ]]; then driver=orders.sh; fi
if [[ ${LAYOUT:-mixed} == matrix ]]; then
  .tools/zero pack --file engine/orders-v1.hex --out .build/v1 --executable >&2
  .tools/zero pack --file engine/orders-scalar.hex --out .build/scalar --executable >&2
  driver=matrix.sh
  set -- v1 scalar orders
else
  set --
fi
archive=duckdb-cli-linux-arm64.tar.gz
if [[ ! -f .build/$archive ]]; then
  gh release download v2.0.1 -R duckdb/duckdb -p "$archive" -D .build
fi
tar -xzf ".build/$archive" -C .build duckdb
docker run --rm -e "LAYOUT=${LAYOUT:-mixed}" --platform linux/arm64 --network none \
  -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
  -w /tmp rust:1.90-slim-bookworm bash "/scripts/$driver" "$@"
