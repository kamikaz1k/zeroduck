#!/bin/bash
# Keep the proof/remote core reproducible alongside the local file-list reader.
set -euo pipefail
cd "$(dirname "$0")/../../.."
dest=.build/zeroduck-stream
wide=.build/zeroduck-stream-wide
if [[ ${1:-} == --if-needed && -x $dest && -x $wide ]]; then
    stale=0
    for f in engine/sql/{reader,frontend}.hex engine/sql/stream/{*.hex,source.sh,wide.sh,build.sh} \
            engine/sql/native/{list-core,arena}.hex engine/sql/adaptive/select.awk; do
        if [[ $f -nt $dest || $f -nt $wide ]]; then stale=1; break; fi
    done
    if (( !stale )); then exit 0; fi
fi
if [[ ! -x .tools/zero ]]; then
    echo 'Missing .tools/zero. Run bash examples/setup.sh from the project root.' >&2
    exit 2
fi
mkdir -p .build
work=$(mktemp -d .build/stream-pack.XXXXXXXX)
trap 'rm -f "$work/reader" "$work/wide" "$work/source.hex"; rmdir "$work"' EXIT
bash engine/sql/stream/source.sh >"$work/source.hex"
.tools/zero pack --file "$work/source.hex" --out "$work/reader" --executable >/dev/null
bash engine/sql/stream/wide.sh >"$work/source.hex"
.tools/zero pack --file "$work/source.hex" --out "$work/wide" --executable >/dev/null
if [[ ${1:-} == --check ]]; then
    .venv/bin/python -B tests/sql/stream_layout.py "$work/reader"
fi
mv -f "$work/reader" "$dest"
mv -f "$work/wide" "$wide"
