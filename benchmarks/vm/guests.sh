#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
common=(--cpus 8 --memory 5g --cap-drop ALL --network none --platform linux/arm64 --user 65534:65534
  -v "$PWD/.build/runtime-bin:/binset:ro" -v "$PWD/benchmarks:/scripts:ro"
  -v "$PWD/.build/real/hits:/host/hits:ro" -v "$PWD/.build/real/decode:/host/decode:ro"
  -v "$PWD/.build/real/yellow_narrow:/host/taxi:ro" -v "$PWD/.build/vm-input:/inputs:ro"
  -e HOME=/tmp -e LC_ALL=C)
image=rust:1.90-slim-bookworm
case $1 in
  create)
    container run --name zerolang-parquet -d --progress none "${common[@]}" \
      -v zerolang-parquet-data:/store -w /store/parquet "$image" sleep infinity ;;
  docker)
    docker run --rm -d --name zpar-diagnostic "${common[@]}" --security-opt=no-new-privileges \
      --memory-swap=5g --cpuset-cpus=0-7 --read-only --mount type=volume,destination=/tmp "$image" sleep 5400 ;;
  apple) shift; exec container exec zerolang-parquet taskset -c 0-7 "$@" ;;
  control) shift; exec docker exec zpar-diagnostic taskset -c 0-7 "$@" ;;
  *) exit 2 ;;
esac
