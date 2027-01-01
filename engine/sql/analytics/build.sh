#!/bin/bash
# Pack literal machine code, validate memory layout and branch ranges, then install.
set -euo pipefail
cd "$(dirname "$0")/../../.."
dest=.build/vm-input/analytics
mkdir -p "$dest"
stage=$(mktemp -d .build/qa-pack.XXXXXXXX)
trap 'rm -f "$stage"/qa-{bind,exec,route} "$stage/exec.hex"; rmdir "$stage"' EXIT
for name in bind route; do
    .tools/zero pack --file "engine/sql/analytics/$name.hex" --out "$stage/qa-$name" --executable >/dev/null
done
bash engine/sql/analytics/executor-source.sh > "$stage/exec.hex"
.tools/zero pack --file "$stage/exec.hex" --out "$stage/qa-exec" --executable >/dev/null
PYTHONPATH="$PWD/benchmarks/analytics:$PWD/.tools/proof-python" \
    .venv/bin/python -B tests/sql/analytics_layout.py "$stage"
for name in qa-bind qa-exec qa-route; do
    if [[ ! -x $dest/$name ]] || ! cmp -s "$stage/$name" "$dest/$name"; then
        mv "$stage/$name" "$dest/$name"
    fi
done
