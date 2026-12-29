#!/bin/bash
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/build .
gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/movielens/meter.c -o meter
echo 'name,wall_ns,user_us,system_us,peak_kib'
for layout in "$@"; do
  ./meter "$layout-build" taskset -c 0-3 bash /scripts/movielens/make-index.sh "$layout"
  ./meter "$layout-fold" taskset -c 0-3 bash /scripts/movielens/make-index.sh "$layout" fold
  sha256sum "$layout.zdi" >&2
  wc -c "$layout.zdi" >&2
done
