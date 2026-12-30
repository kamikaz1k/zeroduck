#!/bin/bash
# Literal ZeroLang overlays over the original streaming reader. The build
# refuses to apply a patch if even one of the old words has moved.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export LC_ALL=C
src=engine/sql/scatter
out=.build/vm-input/remote
mkdir -p "$out"
stage=$(mktemp -d .build/scatter-pack.XXXXXXXX)
trap 'rm -f "$stage"/{partial,gather,source.hex}; rmdir "$stage"' EXIT
for image in partial gather; do
    bash "$src/source.sh" "$image" >"$stage/source.hex"
    .tools/zero pack --file "$stage/source.hex" --out "$stage/$image" --executable >/dev/null
done
if [[ ${1:-} == --check ]]; then
    bash engine/sql/stream/build.sh --if-needed
    .venv/bin/python -B tests/sql/scatter_layout.py "$stage"
fi
for image in partial gather; do
    if [[ ! -x $out/$image ]] || ! cmp -s "$stage/$image" "$out/$image"; then
        mv "$stage/$image" "$out/$image"
    fi
done
