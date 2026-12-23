#!/bin/bash
# Download the pinned shard list on first use. Run each query in Linux ARM64.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
out=$(mktemp -d .build/public-run.XXXXXX)
echo "Writing results to $out"
benchmarks/table.sh >"$out/checks.log"
case ${1:-sample} in
  sample|varied) .venv/bin/python benchmarks/public_data.py >"$out/files.tsv" ;;
  full) .venv/bin/python benchmarks/hits_data.py >"$out/files.tsv" ;;
  *) echo 'Usage: benchmarks/public.sh [sample|full|varied]' >&2; exit 2 ;;
esac
if [[ ! -x .build/duckdb ]]; then
  archive=duckdb-cli-linux-arm64.tar.gz
  if [[ ! -f .build/$archive ]]; then
    gh release download v2.0.1 -R duckdb/duckdb -p "$archive" -D .build
  fi
  tar -xzf ".build/$archive" -C .build duckdb
fi
docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
  -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
  --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash /scripts/public_trials.sh "${1:-sample}" \
  >"$out/runs.csv" 2>"$out/runs.log"
.venv/bin/python benchmarks/public_report.py "$out"
