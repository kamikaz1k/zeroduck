#!/bin/bash
# Build and compare disposable fixtures using only local data.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
base="$root/.build/vm-input"
source benchmarks/remote_stream/env.sh
[[ $# -eq 0 || ( $# -eq 1 && $1 == --peers ) ]] || { echo "Usage: bash benchmarks/scatter/qualify.sh [--peers]" >&2; exit 2; }
stage=$(mktemp -d "$base/sg-verify.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
run_guest() {
    if [[ $(uname -sm) == 'Linux aarch64' ]]; then
        ZD_SCATTER_FIXTURES="$stage" ZD_SCATTER_BIN="$base/remote" \
          PYTHONPATH="$root/benchmarks/movielens:$root/benchmarks/remote_stream" \
          python3 -B -S "benchmarks/scatter/$1"
    else
        local rt=scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
        [[ -x $base/$rt ]] || { echo "Prepare the guest runtime. See benchmarks/scatter/README.md." >&2; exit 1; }
        container exec zerolang-parquet env ZD_SCATTER_FIXTURES="/inputs/$(basename "$stage")" \
          ZD_SCATTER_BIN=/inputs/remote PYTHONPATH=/scripts/movielens:/scripts/remote_stream \
          "/inputs/$rt" -B -S "/scripts/scatter/$1"
    fi
}
if [[ ${1:-} == --peers ]]; then
    bash engine/sql/exchange/build.sh
    run_guest test_route.py
    run_guest test_relations.py
    .venv/bin/python -B benchmarks/scatter/staged_fixtures.py "$stage"
    run_guest test_staged.py
    run_guest test_external.py
    exit 0
fi
.venv/bin/python -B benchmarks/scatter/fixtures.py "$stage"
.venv/bin/python -B benchmarks/remote_stream/model.py --files 128 --width 64 --fan 4 --out "$stage/model"
.venv/bin/python -B benchmarks/scatter/package.py "$stage/bundle" --zip "$stage/worker.zip"
# The guest streams stdout and stderr independently. Wait for unittest's
# progress on stderr to drain before adding the JSON receipt to the log.
run_guest test_scatter.py > "$stage/totals.json"
cat "$stage/totals.json"
run_guest test_wire.py
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1'
pin="$stage/first/pin"
./zeroduck --local-pin "$pin" --readers 4 --batch-files 1 -q "$sql" > "$stage/out"
printf "42,48\n" | cmp - "$stage/out"
./zeroduck --local-pin "$pin" --readers 2 --scan --groups-in-memory 2 -q "$sql" > "$stage/out"
printf "42,48\n" | cmp - "$stage/out"
for arg in "--readers 0" "--readers 17" "--batch-files 9" "--plan-only" "--reads 1" "--scratch-mib 0 --groups-in-memory 1"; do
    if ./zeroduck --local-pin "$pin" $arg -q "$sql" > "$stage/out" 2>"$stage/err"; then
        echo "Accepted invalid option or budget $arg" >&2
        exit 1
    fi
    [[ ! -s $stage/out && -s $stage/err ]] || exit 1
done
echo "CLI indexed, scan, bad combinations and fail-closed limits passed."
