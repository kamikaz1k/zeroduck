#!/bin/bash
# Two comparisons on the same data. Only the observation code changes.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
dir=${1:?balance directory}
p=benchmarks/sql/joins/balance
mkdir -p "$dir/partials"
for width in 1 4 8; do
  file=buffered-policy-$width
  base=$dir
  if [[ $width == 1 ]]; then base=$dir/scale; fi
  sed -e 's/9042010000000000/c042010000000000/g' \
      -e '/^; k1506\./,$ {
        /^; 3015 each worker list/ {
          n
          s/^771e40f9$/31090014/
        }
      }' "$base/$file.hex" > "$dir/partials/$file.hex"
  cat "$p/partials.hex" >> "$dir/partials/$file.hex"
  .tools/zero pack --file "$dir/partials/$file.hex" --out "$dir/partials/$file" --executable
done
.venv/bin/python -B "$p/partials.py" "$dir" > "$dir/partials/readers.txt"
