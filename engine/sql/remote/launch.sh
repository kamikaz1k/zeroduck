#!/bin/bash
# Research adapter. Keep the caller's cwd so the receipt path stays relative to it.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
[[ -f $1 ]] || { echo 'R2 pin file is missing.' >&2; exit 2; }
for f in plan reader empty.parquet schema.parquet; do
    if [[ ! -s "$root/.build/vm-input/remote/$f" ]]; then
        echo 'Prepare the R2 reader and guest first. See benchmarks/remote_stream/README.md.' >&2
        exit 2
    fi
done
if [[ -z ${ZERODUCK_R2_BUCKET:-} ]]; then
    echo 'Set ZERODUCK_R2_BUCKET to the private research bucket.' >&2
    exit 2
fi
export PYTHONPATH="$root/benchmarks/movielens"
args=(--require-r2 --prefetch-files --pin "$1" --sql "$2" --groups "$3" --scratch-mib "$4")
if [[ $5 == 1 ]]; then args+=(--stats); fi
shift 5
exec "$root/.venv/bin/python" -B -S "$root/benchmarks/remote_stream/cli.py" "${args[@]}" "$@"
