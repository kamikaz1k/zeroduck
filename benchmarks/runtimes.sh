#!/bin/bash
# Start both services first and make the same rust:1.90-slim-bookworm arm64
# image available in both stores. Requires existing ClickBench and taxi fixtures.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/runtime-results.XXXXXX)
echo "Saving results to $out"
bash tests/layout.sh >"$out/layout.log"
mkdir -p .build/runtime-bin
cp .build/table .build/duckdb .build/runtime-bin/
.venv/bin/python benchmarks/runtime_data.py >"$out/projected.sha256"
cmp "$out/projected.sha256" benchmarks/results/runtimes/projected.sha256
image=rust:1.90-slim-bookworm
common=(--rm -d --cpus 8 --memory 5g --cap-drop ALL --network none --platform linux/arm64 --user 65534:65534
        -v "$PWD/.build/runtime-bin:/binset:ro" -v "$PWD/benchmarks:/scripts:ro"
        -v "$PWD/.build/real/hits:/data/hits:ro" -v "$PWD/.build/real/decode:/data/decode:ro"
        -v "$PWD/.build/real/yellow_narrow:/data/taxi:ro")
apple_name=zpar-apple-$$
docker_name=zpar-docker-$$
cleanup() {
  if [[ ${docker_started:-0} == 1 ]]; then docker stop -t 1 "$docker_name" >/dev/null || true; fi
  if [[ ${apple_started:-0} == 1 ]]; then container stop "$apple_name" >/dev/null || true; fi
}
trap cleanup EXIT
container run "${common[@]}" --name "$apple_name" "$image" sleep 2400
apple_started=1
docker run "${common[@]}" --name "$docker_name" --security-opt=no-new-privileges --memory-swap=5g \
  --cpuset-cpus=0-7 --read-only --mount type=volume,destination=/tmp "$image" sleep 2400
docker_started=1
docker exec "$docker_name" taskset -c 0-7 bash /scripts/runtime_stage.sh >"$out/docker-stage.log" 2>&1
container exec "$apple_name" taskset -c 0-7 bash /scripts/runtime_stage.sh >"$out/apple-stage.log" 2>&1
bash benchmarks/runtime_matrix.sh "$out" "$docker_name" "$apple_name"
.venv/bin/python benchmarks/runtime_startup.py >"$out/startup.csv"
.venv/bin/python benchmarks/runtime_report.py "$out" >"$out/tables.md"
cat "$out/tables.md"
