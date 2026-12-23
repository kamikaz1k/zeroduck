#!/bin/bash
# Prepare the original, projected and one-file inputs with public.sh first.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/scaling.XXXXXX)
echo "Writing results to $out"
tests/layout.sh
.tools/zero pack --file engine/table-v10.hex --out .build/control-v10 --executable
.tools/zero pack --file engine/table-v11.hex --out .build/wide --executable
.venv/bin/python benchmarks/skew.py
docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
  -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
  --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash /scripts/paired.sh "${1:-sample}" \
  >"$out/paired.csv" 2>"$out/paired.log"
.venv/bin/python benchmarks/paired_report.py "$out/paired.csv"
