#!/bin/bash
set -euo pipefail
cd /bench/join-tests/scale
for n in 256 32768 131072; do
  for kind in scalar grouped; do
    opts=()
    if [[ $kind == grouped ]]; then opts=(--by attr); fi
    for r in {0..12}; do
      order=(reduced join)
      if ((r%2)); then order=(join reduced); fi
      for bin in "${order[@]}"; do
        start=$EPOCHREALTIME
        /bench/build-$bin-$kind "${opts[@]}" d$n.parquet dk nn 0 fk lt 262144 amount '#' random$n-0.parquet >/tmp/empty
        end=$EPOCHREALTIME
        [[ ! -s /tmp/empty ]]
        echo "$kind,$n,$bin,$r,$((10#${end/./}-10#${start/./}))"
      done
    done
  done
done
