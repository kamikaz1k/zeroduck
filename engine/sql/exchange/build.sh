#!/bin/bash
# Read-only verification of the directly authored executable follows packing.
set -euo pipefail
cd "$(dirname "$0")/../../.."
dest=.build/vm-input/remote
mkdir -p "$dest"
stage=$(mktemp -d .build/exchange-pack.XXXXXXXX)
trap 'rm -f "$stage"/{route,relations,external,ordered,source.hex}; rmdir "$stage"' EXIT
.tools/zero pack --file engine/sql/exchange/route.hex --out "$stage/route" --executable >/dev/null
.venv/bin/python -B tests/sql/route_layout.py "$stage/route"
bash engine/sql/scatter/source.sh ordered >"$stage/source.hex"
.tools/zero pack --file "$stage/source.hex" --out "$stage/ordered" --executable >/dev/null
bash engine/sql/exchange/source.sh >"$stage/source.hex"
.tools/zero pack --file "$stage/source.hex" --out "$stage/relations" --executable >/dev/null
bash engine/sql/exchange/external.sh >"$stage/source.hex"
.tools/zero pack --file "$stage/source.hex" --out "$stage/external" --executable >/dev/null
.venv/bin/python -B tests/sql/relation_layout.py "$stage" "$dest"
for name in route ordered relations external; do
    if [[ ! -x $dest/$name ]] || ! cmp -s "$stage/$name" "$dest/$name"; then
        mv "$stage/$name" "$dest/$name"
    fi
done
