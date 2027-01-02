#!/bin/bash
# Local only. Copy inputs once and run every timed engine on native Linux files.
set -euo pipefail
cd "$(dirname "$0")/../.."
case ${1:-} in check|capacity|archive|startup|stress|permuted|labels) mode=$1; shift ;;
    *) echo 'Usage: bash benchmarks/single_node/external.sh check|capacity|archive|startup|stress|permuted|labels [options]' >&2; exit 2 ;;
esac
if [[ $mode == stress || $mode == permuted || $mode == labels ]]; then
    (( $(df -Pk . | awk 'END {print $4}') > 16*1024*1024 )) || { echo 'Need host disk headroom' >&2; exit 2; }
fi
mkdir -p .build/vm-input
stage=$(mktemp -d .build/vm-input/zd-distinct.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
chmod 755 "$stage"
mkdir "$stage/.build"
cp .build/zeroduck-adaptive "$stage/adaptive"
bash engine/sql/external/source.sh >"$stage/test.hex"
.tools/zero pack --file "$stage/test.hex" --out "$stage/external" --executable >/dev/null
cp "$stage/external" "$stage/.build/zeroduck-external"
cp tests/sql/{external_cases,external_guest,adaptive_guest}.py "$stage/"
cp benchmarks/single_node/{adaptive,external}.py "$stage/"
cp examples/orders.parquet "$stage/"
archive=.build/single-node/iceblood-0.5.0-linux-arm64.tar.gz
echo "cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d  $archive" | shasum -a 256 -c - >&2
tar -xzf "$archive" -C "$stage" iceblood
if [[ $mode == check || $mode == capacity ]]; then
    mkdir "$stage/engine"
    if [[ $mode == check ]]; then cp bin/zeroduck "$stage/native"; fi
    cp table zeroduck "$stage/"
    cp engine/repl.sh "$stage/engine/"
    .venv/bin/python -B tests/sql/external_cases.py "$stage"
    for change in engine/sql/external/controls/*.hex; do
        name=$(basename "$change" .hex)
        awk -v expected=21264 -f engine/sql/adaptive/select.awk "$stage/test.hex" "$change" >"$stage/control.hex"
        .tools/zero pack --file "$stage/control.hex" --out "$stage/$name" --executable >/dev/null
    done
    .venv/bin/python -B tests/sql/external_layout.py "$stage/external" "$stage" >&2
elif [[ $mode == archive ]]; then
    mkdir "$stage/joins"
    .venv/bin/python -B benchmarks/sql/joins/fixtures.py "$stage/joins" >"$stage/joins.sha256"
    cmp "$stage/joins.sha256" benchmarks/results/sql-joins/timings/fixtures.sha256
fi
container exec zerolang-parquet bash -euc '
    export W
    W=$(mktemp -d /tmp/zd-distinct.XXXXXXXX)
    trap '\''rm -rf -- "$W"'\'' EXIT
    cp -R "$1"/. "$W"/
    shift
    cd "$W"
    ulimit -c 0
    cp /store/parquet/duckdb .
    mkdir tmp home
    export HOME="$W/home" PYTHONPATH=/scripts/single_node LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1
    python=/inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
    cc -std=c11 -O2 -Wall -Wextra -Werror -o measure /scripts/single_node/measure.c
    # This frozen comparison pins the raw external image and its controls.
    ZERODUCK_SQL_READER=external "$python" -B -S external_guest.py "$@"
' bash "/inputs/$(basename "$stage")" "$mode" "$@"
