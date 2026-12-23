#!/bin/bash
# Same host files on both guests, without duplicating the 14.7 GB in Docker.
set -euo pipefail
cd "$(dirname "$0")/../.."
for tag in control-1 apple-1 apple-2 control-2; do
  rt=${tag%-*}
  block=${tag#*-}
  cases='original37:8 original38:8'
  if [[ $block == 2 ]]; then cases='original38:8 original37:8'; fi
  echo "$tag"
  benchmarks/vm/guests.sh "$rt" env ORIGINAL=/host/hits CASES="$cases" ROUNDS=5 \
    bash /scripts/vm/query.sh "$rt" mounted "$block" >"$1/$rt-mounted-$block.csv" 2>"$1/$rt-mounted-$block.log"
done
