#!/bin/bash
# Offline checks use the pinned Apple ARM64 guest and cached binaries.
set -euo pipefail
cd "$(dirname "$0")/../.."
[[ $# == 1 && ( $1 == check || $1 == time || $1 == repeat ) ]] || exit 2
mode=$1
stage=$(mktemp -d .build/vm-input/zd-sparse.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
chmod 755 "$stage"
mkdir "$stage/.build"
cp .build/zeroduck-{text,sparse} "$stage/.build/"
archive=.build/single-node/iceblood-0.5.0-linux-arm64.tar.gz
if [[ -f $archive ]]; then
    echo "cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d  $archive" | shasum -a 256 -c - >&2
    tar -xzf "$archive" -C "$stage" iceblood
elif [[ $mode != check ]]; then
    echo "Missing pinned Iceblood archive. See benchmarks/single_node/run.sh." >&2
    exit 1
else
    echo "Iceblood unmeasured. No cached archive for the offline suite." >&2
fi
if [[ $mode == check ]]; then
    cp .build/zeroduck-external "$stage/.build/"
    cp zeroduck table "$stage/"
    mkdir "$stage/engine" "$stage/examples"
    cp engine/repl.sh "$stage/engine/"
    cp examples/{orders,customer_segments}.parquet "$stage/examples/"
    .venv/bin/python -B tests/sql/join_transforms.py "$stage/transform"
else
    if [[ $mode == time ]]; then
        cp examples/orders.parquet "$stage/"
        mkdir "$stage/joins"
        .venv/bin/python -B benchmarks/sql/joins/fixtures.py "$stage/joins" > "$stage/joins.sha256"
        cmp "$stage/joins.sha256" benchmarks/results/sql-joins/timings/fixtures.sha256
    fi
    .venv/bin/python -B benchmarks/hosted/fixtures.py --spacing "$stage/controls" >&2
    cmp "$stage/controls/catalog.json" benchmarks/hosted/spacing.json
    .venv/bin/python -B benchmarks/single_node/offsets.py "$stage/controls"
    cmp "$stage/controls/offsets.json" benchmarks/hosted/offsets.json
fi
container exec zerolang-parquet bash -euc '
    export W
    W=$(mktemp -d /tmp/zd-node-sparse.XXXXXXXX)
    trap '\''rm -rf -- "$W"'\'' EXIT
    cp -R "$1"/. "$W"/
    cd "$W"
    cp /store/parquet/duckdb .
    mkdir tmp home
    export HOME="$W/home" LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1
    cc -std=c11 -O2 -Wall -Wextra -Werror -o measure /scripts/single_node/measure.c
    /inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13 -B -S /scripts/single_node/sparse.py "$2"
' bash "/inputs/$(basename "$stage")" "$mode"
