#!/bin/bash
# Run after preparing original ClickBench hits/0.parquet through hits/7.parquet.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/strings.XXXXXX)
echo "Results in $out"
bash benchmarks/table.sh | tee "$out/checks.log"
.tools/zero pack --file experiments/string-scalar.hex --out .build/string-scalar --executable
.tools/zero pack --file benchmarks/sampler-v14.hex --out .build/profile-v14 --executable
.venv/bin/python tests/string_data.py >"$out/input.log"
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
run /scripts/string_profile.sh >"$out/reader.pc"
.venv/bin/python benchmarks/byte_profile_report.py "$out/reader.pc"
for suite in byte1 byte8 byteText; do
  run /scripts/join_trials.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
  .venv/bin/python benchmarks/reduce_report.py "$out/$suite.csv"
done
.venv/bin/python benchmarks/string_storage.py "$out" >"$out/storage.log"
.venv/bin/python benchmarks/storage_report.py "$out" | tee "$out/storage.md"
