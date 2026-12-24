#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
[[ $# == 0 || ( $# == 1 && $1 == --stages ) ]] || { echo 'Usage: bash tests/sql/layout.sh [--stages]' >&2; exit 2; }
mkdir -p .build
tmp=$(mktemp -d .build/sql-pack.XXXXXXXX)
trap 'rm -f "$tmp/query.hex" "$tmp/reader"; rmdir "$tmp"' EXIT
cat engine/sql/reader.hex engine/sql/frontend.hex >"$tmp/query.hex"
.tools/zero pack --file "$tmp/query.hex" --out "$tmp/reader" --executable
.venv/bin/python tests/sql/layout.py "$tmp/reader"
mv -f "$tmp/reader" .build/zeroduck-sql
function pack_join_reader() {
    local name=$1
    shift
    bash engine/sql/join/source.sh "$@" >"$tmp/query.hex"
    .tools/zero pack --file "$tmp/query.hex" --out "$tmp/reader" --executable
    .venv/bin/python tests/sql/join_layout.py "$tmp/reader"
    mv -f "$tmp/reader" ".build/$name"
}
pack_join_reader join-bounded --bounded
pack_join_reader zeroduck-joins
# Both executables have the same size. Pin which one the CLI runs.
[[ $(shasum -a 256 < .build/zeroduck-joins | cut -d' ' -f1) == b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6 ]]
[[ $(shasum -a 256 < .build/join-bounded | cut -d' ' -f1) == 8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921 ]]
if [[ ${1:-} == --stages ]]; then
    pack_join_reader join-fixed --hash
    pack_join_reader join-dense --dense
    pack_join_reader join-reduce --reduce
    pack_join_reader join-attribute --attribute
    pack_join_reader join-buffered --buffered
    cmp .build/join-buffered .build/zeroduck-joins
fi
