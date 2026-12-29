#!/bin/bash
# Start only the named, network-isolated experimental guests. Their inputs
# contain size metadata and dedicated projection scratch, never a host login.
set -euo pipefail
cd "$(dirname "$0")/../.."
nodes=$PWD/.build/census/nodes
runtime=$nodes/runtime
case "$1" in
  prepare)
    mkdir -p "$runtime"
    cp .build/runtime-bin/sql-compact "$runtime/zero"
    cp .build/duckdb .build/vm-input/ml32/{delta,fold,probe} .build/vm-input/census/{ingest-snappy,cache} "$runtime/"
    # Reuse the expected pinned values checked by the original guest.
    for name in zero duckdb delta fold probe ingest-snappy cache; do
        sha=$(shasum -a 256 "$runtime/$name" | cut -d' ' -f1)
        grep -Fq "$sha" benchmarks/census/guest.sh
        printf '%s  %s\n' "$sha" "$name"
    done > "$runtime/checks"
    ;;
  start|status|stop)
    action=$1
    shift
    for role in "$@";do
        case "$role" in reader-a|reader-b|worker-a|worker-b|worker-c|worker-d) ;; *) exit 2;; esac
        name=zeroduck-$role
        if [[ $action == start ]];then
            test "$(wc -l < "$runtime/checks")" -eq 7
            mkdir -p "$nodes/$role/project"
            cp .build/vm-input/census/sizes "$nodes/$role/sizes"
            container run --rm -d --progress none --name "$name" --cpus 4 --memory 1536m \
              --cap-drop ALL --network none --platform linux/arm64 --user 65534:65534 \
              -v "$runtime:/store/parquet:ro" -v "$PWD/benchmarks/census:/scripts/census:ro" \
              -v "$PWD/benchmarks/movielens:/scripts/movielens:ro" -v "$nodes/$role:/inputs/census:ro" \
              -e HOME=/tmp -e LC_ALL=C -w /tmp rust:1.90-slim-bookworm sleep infinity
            container exec "$name" bash /scripts/census/isolated.sh prepare
        fi
        if [[ $action == stop ]];then
            container stop "$name"
        else
            container exec "$name" bash -ec 'test -e /tmp/ml32/ready; cat /proc/sys/kernel/random/boot_id'
        fi
    done ;;
  *) exit 2 ;;
esac
