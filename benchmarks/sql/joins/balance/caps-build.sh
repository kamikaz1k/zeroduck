#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../../.."
dir=${1:?balance directory}
name=buffered-policy-2
sed '/^; k1506\./,$ {
     /^; 4426 one shared path/,/^; 4432 keep parent/s/^090180d2$/490080d2/
   }' "$dir/buffered-policy-8.hex" > "$dir/$name.hex"
.tools/zero pack --file "$dir/$name.hex" --out "$dir/$name" --executable
.venv/bin/python -B benchmarks/sql/joins/balance/caps.py "$dir" > "$dir/caps-reader.txt"
