#!/bin/bash
# Same input preparation as cache.sh. Run timing suites separately.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/lookup.XXXXXX)
echo "Writing results to $out"
benchmarks/table.sh >"$out/checks.log"
.tools/zero pack --file engine/table-v13.hex --out .build/control-v13 --executable
for v in lookup lookup-probe inline; do
  .tools/zero pack --file "experiments/$v.hex" --out ".build/$v" --executable
done
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
run -c 'ENGINE=/bench/inline bash /scripts/table_check.sh' >"$out/inline-checks.log"
run /scripts/lookup_probe.sh >"$out/probe.log"
for suffix in '' -repeat -inline; do
  run /scripts/paired.sh "cache-lookup$suffix" >"$out/linux$suffix.csv" 2>"$out/linux$suffix.log"
  .venv/bin/python benchmarks/native_report.py "$out/linux$suffix.csv"
done
