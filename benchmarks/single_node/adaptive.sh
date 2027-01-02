#!/bin/bash
# Local ARM64 guest only. Run the accelerated, forced and reference engines
# in sequence. No benchmark downloads, object storage or shared query cache.
set -euo pipefail
cd "$(dirname "$0")/../.."
case ${1:-} in check|groups|joins|spacing|archive|startup) mode=$1; shift ;;
    *) echo 'Usage: bash benchmarks/single_node/adaptive.sh check|groups|joins|spacing|archive|startup [options]' >&2; exit 2 ;;
esac
mkdir -p .build/vm-input
stage=$(mktemp -d .build/vm-input/zd-strategies.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
chmod 755 "$stage"
mkdir "$stage/.build"
cp .build/zeroduck-adaptive "$stage/.build/"
cp .build/zeroduck-adaptive "$stage/adaptive"
cp .build/zeroduck-sparse "$stage/baseline"
cp .build/zeroduck-stream "$stage/stream"
cp tests/sql/adaptive_guest.py "$stage/"
cp benchmarks/single_node/adaptive.py "$stage/"
archive=.build/single-node/iceblood-0.5.0-linux-arm64.tar.gz
if [[ -f $archive ]]; then
    echo "cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d  $archive" | shasum -a 256 -c - >&2
    tar -xzf "$archive" -C "$stage" iceblood
elif [[ $mode != check ]]; then
    echo "Missing Iceblood archive. See benchmarks/single_node/run.sh." >&2
    exit 1
fi
for control in general shared tiny tiny-general tiny-shared; do
    bash engine/sql/adaptive/source.sh "--$control" >"$stage/test.hex"
    .tools/zero pack --file "$stage/test.hex" --out "$stage/$control" --executable >/dev/null
done
.venv/bin/python -B tests/sql/adaptive_layout.py "$stage/adaptive" "$stage" >&2
if [[ $mode == check || $mode == groups ]]; then
    .venv/bin/python -B tests/sql/adaptive_cases.py "$stage" groups >&2
fi
if [[ $mode == check || $mode == joins ]]; then
    .venv/bin/python -B tests/sql/adaptive_cases.py "$stage" joins >&2
fi
if [[ $mode == check || $mode == startup ]]; then
    cp table zeroduck "$stage/"
    mkdir "$stage/engine"
    cp engine/repl.sh "$stage/engine/"
    if [[ $mode == check ]]; then
        .venv/bin/python -B tests/sql/join_transforms.py "$stage/transform" >&2
    else
        cp examples/orders.parquet "$stage/"
    fi
elif [[ $mode == groups ]]; then
    .venv/bin/python -B tests/sql/adaptive_cases.py "$stage" locality >&2
fi
if [[ $mode == spacing ]]; then
    .venv/bin/python -B benchmarks/hosted/fixtures.py --spacing "$stage/controls" >&2
    cmp "$stage/controls/catalog.json" benchmarks/hosted/spacing.json
    .venv/bin/python -B benchmarks/single_node/offsets.py "$stage/controls"
    cmp "$stage/controls/offsets.json" benchmarks/hosted/offsets.json
elif [[ $mode != check && $mode != startup && " $* " != *" --synthetic "* ]]; then
    cp examples/orders.parquet "$stage/"
    if [[ $mode != groups ]]; then
        mkdir "$stage/joins"
        .venv/bin/python -B benchmarks/sql/joins/fixtures.py "$stage/joins" >"$stage/joins.sha256"
        cmp "$stage/joins.sha256" benchmarks/results/sql-joins/timings/fixtures.sha256
    fi
fi
container exec zerolang-parquet bash -euc '
    export W
    W=$(mktemp -d /tmp/zd-node-strategies.XXXXXXXX)
    trap '\''rm -rf -- "$W"'\'' EXIT
    cp -R "$1"/. "$W"/
    mode=$2
    shift 2
    cd "$W"
    ulimit -c 0
    cp /store/parquet/duckdb .
    mkdir tmp home
    export HOME="$W/home" PYTHONPATH=/scripts/single_node LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1
    python=/inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
    if [[ $mode == check ]]; then
        ZERODUCK_SQL_READER=adaptive "$python" -B -S adaptive_guest.py all "$@"
    else
        cc -std=c11 -O2 -Wall -Wextra -Werror -o measure /scripts/single_node/measure.c
        "$python" -B -S adaptive.py "$mode" "$@"
    fi
' bash "/inputs/$(basename "$stage")" "$mode" "$@"
