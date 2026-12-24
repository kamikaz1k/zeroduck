#!/bin/bash
# New executables are benchmark-only. All instructions are literal ZeroLang words.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
src=${1:?directory from profile/build.sh}
out=${2:?balance output directory}
mkdir -p "$out"
for engine in files files-codec groups-codec buffered-policy; do
  for width in 8 4; do
    id=$engine-$width
    if [[ $width == 8 ]]; then
      cp "$src/$engine.hex" "$out/$id.hex"
    else
      # k4428 supplies both the fixed worker count and file-claim cap.
      sed '/^; k1506\./,$ {
        /^; 4426 one shared path/,/^; 4432 keep parent/s/^090180d2$/890080d2/
      }' \
        "$src/$engine.hex" >"$out/$id.hex"
    fi
    .tools/zero pack --file "$out/$id.hex" --out "$out/$id" --executable
    # Route only process start and exit to the existing timestamp probe.
    sed -e 's/b0be400000000000/9042410000000000/' \
        -e 's/9042010000000000/f043010000000000/g' \
        -e 's/a1deff54 a5020014 a80b80d2/a1deff54 a5020014 1c0f0014/' \
        -e '/^; k1506\./,$ {
          s/^82070014$/2b0b0014/
          /^4b1500f9$/ {
            n
            s/^000080d2$/e50a0014/
          }
        }' "$out/$id.hex" > "$out/$id-time.hex"
    sed -n '/^; k5368\./,$p' "$src/files-time.hex" >> "$out/$id-time.hex"
    .tools/zero pack --file "$out/$id-time.hex" --out "$out/$id-time" --executable
  done
done
.venv/bin/python -B benchmarks/sql/joins/balance/check.py "$src" "$out" > "$out/readers.txt"
