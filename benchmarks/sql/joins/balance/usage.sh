#!/bin/bash
# This variant changes only the parent wait. Worker code is untouched.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
dir=${1:?balance directory}
mkdir -p "$dir/usage"
for name in files files-codec buffered-policy; do
  id=$name-8
  sed -e 's/9042010000000000/d042010000000000/g' \
      -e '/^; k1506\./,$ {
        /^; 2497 wait/,/^; 2513 child/s/^010000d4$/320b0014/
      }' "$dir/$id.hex" > "$dir/usage/$id.hex"
  cat benchmarks/sql/joins/balance/usage.hex >> "$dir/usage/$id.hex"
  .tools/zero pack --file "$dir/usage/$id.hex" --out "$dir/usage/$id" --executable
done
.venv/bin/python -B benchmarks/sql/joins/balance/check_usage.py "$dir" > "$dir/usage/readers.txt"
