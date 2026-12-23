#!/bin/bash
# Run after public.sh and public.sh full. Requires guest CPUs 0..7 for the affinity arm.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/cache.XXXXXX)
echo "Writing results to $out"
benchmarks/table.sh >"$out/checks.log"
.tools/zero pack --file engine/table-v12.hex --out .build/control-v12 --executable
for v in aligned compact batch window split-probe window-probe pinned; do
  .tools/zero pack --file "experiments/$v.hex" --out ".build/$v" --executable
done
runner=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro"
  -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777
  --memory=3g)
run() { "${runner[@]}" "${limits[@]}" rust:1.90-slim-bookworm bash "$@"; }
limits=(--pids-limit=128)
run /scripts/topology.sh >"$out/topology.log"
run /scripts/placement.sh >"$out/placement.log"
run /scripts/split_probe.sh >"$out/split.log"
run -c 'PROBE=window-probe bash /scripts/split_probe.sh' >"$out/window-probe.log"
run -c 'ENGINE=/bench/window bash /scripts/table_check.sh' >"$out/window-check.log"
run /scripts/cache_memory.sh >"$out/memory.csv"
for test in cache cache-window cache-final cache-affinity cache-eight; do
  mode=$test
  if [[ $test == cache-eight ]]; then limits+=(--cpuset-cpus=0-7); mode=cache-affinity; fi
  run /scripts/paired.sh "$mode" >"$out/$test.csv" 2>"$out/$test.log"
  .venv/bin/python benchmarks/cache_report.py "$out/$test.csv"
done
.venv/bin/python benchmarks/cache_traffic.py >"$out/traffic.csv"
