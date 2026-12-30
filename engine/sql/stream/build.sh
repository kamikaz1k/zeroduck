#!/bin/bash
# Build one immutable reader for the launcher or the Linux ARM64 guest.
set -euo pipefail
cd "$(dirname "$0")/../../.."
dest=.build/zeroduck-stream
if [[ ${1:-} == --if-needed && -x $dest ]]; then
    stale=0
    for f in engine/sql/{reader,frontend}.hex engine/sql/stream/{*.hex,source.sh,build.sh}; do
        if [[ $f -nt $dest ]]; then stale=1; break; fi
    done
    if (( !stale )); then exit 0; fi
fi
if [[ ! -x .tools/zero ]]; then
    echo 'Missing .tools/zero. Run bash examples/setup.sh from the project root.' >&2
    exit 2
fi
mkdir -p .build
work=$(mktemp -d .build/stream-pack.XXXXXXXX)
trap 'rm -f "$work/reader" "$work/source.hex"; rmdir "$work"' EXIT
bash engine/sql/stream/source.sh >"$work/source.hex"
.tools/zero pack --file "$work/source.hex" --out "$work/reader" --executable >/dev/null
if [[ ${1:-} == --check ]]; then
    .venv/bin/python -B tests/sql/stream_layout.py "$work/reader"
fi
mv -f "$work/reader" "$dest"
