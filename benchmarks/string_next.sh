#!/bin/bash
# Requires the eight original ClickBench shards and Linux ARM64 DuckDB CLI.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/string-next.XXXXXX)
echo "Results in $out"
bash benchmarks/table.sh | tee "$out/validation.log"
.tools/zero pack --file experiments/byte-v15.hex --out .build/byte-v15 --executable
.tools/zero pack --file engine/table-v16.hex --out .build/byte-v16 --executable
.tools/zero pack --file benchmarks/sampler-byte.hex --out .build/profile-byte --executable
.venv/bin/python tests/project_strings.py | tee "$out/projection.log"
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
for suite in byteFixed8 byteLayoutsnappy byteLayoutnone byteFixed1; do
  run /scripts/join_trials.sh time "$suite" >"$out/long-$suite.csv" 2>"$out/long-$suite.log"
  .venv/bin/python benchmarks/reduce_report.py "$out/long-$suite.csv"
done
run /scripts/join_trials.sh time byteFixed8 >"$out/repeat-byteFixed8.csv" 2>"$out/repeat-byteFixed8.log"
.venv/bin/python benchmarks/reduce_report.py "$out/"*-byteFixed8.csv
run /scripts/byte_workers.sh >"$out/worker.pc"
run /scripts/join_trials.sh time byteFixedModel >"$out/check-byteFixedModel.csv" 2>"$out/check-byteFixedModel.log"
.venv/bin/python benchmarks/byte_workers.py "$out/worker.pc"
bash benchmarks/byte_tables.sh "$out" >"$out/tables.md"
