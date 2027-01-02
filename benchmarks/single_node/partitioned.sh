#!/bin/bash
# Physical Linux ARM64 only. Cold processes, local VM-native copies, no services.
set -euo pipefail
cd "$(dirname "$0")/../.."
case ${1:-} in
    check|plans|indexed|archive|stress|startup) mode=$1; shift ;;
    *) echo "Usage: $0 check|plans|indexed|archive|stress|startup [--only name ...] [--cycles n]" >&2; exit 2 ;;
esac
(( $(df -Pk . | awk 'END {print $4}') > 16*1024*1024 )) || { echo 'Need 16 GiB host headroom' >&2; exit 2; }
mkdir -p .build/vm-input
stage=$(mktemp -d .build/vm-input/zd-partitioned.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
chmod 755 "$stage"
mkdir "$stage/bin"
cp bin/zeroduck "$stage/bin/"
cp examples/orders.parquet "$stage/"
cp tests/sql/{external_cases,adaptive_guest,partitioned_guest}.py "$stage/"
archive=.build/single-node/iceblood-0.5.0-linux-arm64.tar.gz
echo "cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d  $archive" | shasum -a 256 -c - >&2
tar -xzf "$archive" -C "$stage" iceblood
# Rebuild the first standalone CLI independently of all later hooks.
{ bash engine/sql/external/source.sh; cat engine/sql/native/cli.hex; } |
    awk -v expected=21494 -f engine/sql/adaptive/select.awk - tests/sql/first_cli.hex >"$stage/first.hex"
.tools/zero pack --file "$stage/first.hex" --out "$stage/before" --executable >/dev/null
case $mode in
    indexed)
        cp tests/sql/indexed_plans.py "$stage/"
        PYTHONPATH=benchmarks/analytics:benchmarks/remote_stream:benchmarks/movielens \
            .venv/bin/python -B tests/sql/indexed_plans.py "$stage" ;;
    plans)
        cp .build/zeroduck-stream-wide "$stage/stream"
        cp examples/customer_segments.parquet tests/sql/plan_cases.py "$stage/"
        .venv/bin/python -B tests/sql/plan_cases.py "$stage" ;;
    check)
        bash engine/sql/native/source.sh |
            awk -v expected="$(( $(wc -c <bin/zeroduck) / 4 ))" -f engine/sql/adaptive/select.awk - tests/sql/short_logs.hex >"$stage/short.hex"
        .tools/zero pack --file "$stage/short.hex" --out "$stage/short" --executable >/dev/null
        .venv/bin/python -B tests/sql/partitioned_cases.py "$stage" ;;
    archive)
        mkdir "$stage/joins"
        .venv/bin/python -B benchmarks/sql/joins/fixtures.py "$stage/joins" >"$stage/joins.sha256"
        cmp "$stage/joins.sha256" benchmarks/results/sql-joins/timings/fixtures.sha256 ;;
esac
container exec zerolang-parquet bash -euc '
    export W
    W=$(mktemp -d /tmp/zd-partitioned.XXXXXXXX)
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
    "$python" -B -S partitioned_guest.py "$@"
' bash "/inputs/$(basename "$stage")" "$mode" "$@"
