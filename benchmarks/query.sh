#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
case ${1:-} in ''|--benchmark) ;; *) echo 'Usage: benchmarks/query.sh [--benchmark]' >&2; exit 2 ;; esac
mkdir -p .build
.tools/zero pack --file engine/query.hex --out .build/query --executable
.venv/bin/python tests/query_fixtures.py
runner=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
        --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro"
        -v "$PWD/benchmarks:/scripts:ro" -w /bench)
"${runner[@]}" rust:1.90-slim-bookworm bash /scripts/query_check.sh
if [[ ${1:-} == --benchmark ]]; then
  archive=duckdb-cli-linux-arm64.tar.gz
  if [[ ! -f .build/$archive ]]; then
    gh release download v2.0.1 -R duckdb/duckdb -p "$archive" -D .build
  fi
  tar -xzf ".build/$archive" -C .build duckdb
  out=$(mktemp -d .build/query-run.XXXXXX)
  echo "Writing results to $out"
  "${runner[@]}" --mount type=volume,destination=/tmp rust:1.90-slim-bookworm bash /scripts/query_trials.sh >"$out/runs.csv" 2>"$out/runs.log"
  .venv/bin/python benchmarks/query_summary.py "$out"
fi
