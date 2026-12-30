#!/bin/bash
# Repeat both settings, reversing the order between blocks. An existing
# complete block is left untouched. All checks are performed by bench.py.
set -euo pipefail
cd "$(dirname "$0")/../.."
source benchmarks/remote_stream/env.sh
r=${1:?pass the experiment folder}
v=$r/pb-r2
for block in 2-6 2-1 3-1 3-6; do
    out=$r/pb-repeat-$block
    rep=${block%-*}
    width=${block#*-}
    order=(zi di)
    if [[ $width == 6 ]]; then order=(di zi); fi
    .venv/bin/python -B benchmarks/remote_stream/bench.py \
        --pin "$v/pin" --oracle "$r/pb-oracle.json" --groups 4 --frame 64 \
        --data-cache-mib 1 --index-window "$width" --first-rep "$rep" \
        --cases scatter512 local2048 scatter2048 --out "$out" --configs "${order[@]}"
done
