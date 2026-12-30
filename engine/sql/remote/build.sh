#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=.build/vm-input/remote
mkdir -p "$out"
stage=$(mktemp -d .build/remote-pack.XXXXXXXX)
trap 'rm -f "$stage"/{reader,plan,source.hex}; rmdir "$stage"' EXIT
for mode in reader plan; do
    bash engine/sql/remote/source.sh "$mode" >"$stage/source.hex"
    .tools/zero pack --file "$stage/source.hex" --out "$stage/$mode" --executable >/dev/null
done
if [[ ${1:-} == --check ]]; then
    bash engine/sql/stream/build.sh --if-needed
    .venv/bin/python -B tests/sql/remote_layout.py "$stage"
fi
for mode in reader plan; do
    # Keep a running guest's read-only executable stable on the shared mount.
    if [[ ! -x $out/$mode ]] || ! cmp -s "$stage/$mode" "$out/$mode"; then
        mv "$stage/$mode" "$out/$mode"
    fi
done
