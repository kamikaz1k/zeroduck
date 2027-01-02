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
bash engine/sql/stream/build.sh --check
bash engine/sql/remote/build.sh --check
bash engine/sql/scatter/build.sh --check
bash engine/sql/exchange/build.sh
function pack_join_reader() {
    local name=$1
    shift
    bash engine/sql/join/source.sh "$@" >"$tmp/query.hex"
    .tools/zero pack --file "$tmp/query.hex" --out "$tmp/reader" --executable
    case "$name" in
      zeroduck-external) .venv/bin/python tests/sql/external_layout.py "$tmp/reader" ;;
      zeroduck-adaptive) .venv/bin/python tests/sql/adaptive_layout.py "$tmp/reader" ;;
      zeroduck-sparse) .venv/bin/python tests/sql/sparse_layout.py "$tmp/reader" ;;
      zeroduck-text) .venv/bin/python tests/sql/text_layout.py "$tmp/reader" ;;
      zeroduck-shared|zeroduck-decoder) .venv/bin/python tests/sql/compact_layout.py "$tmp/reader" ;;
      *) .venv/bin/python tests/sql/join_layout.py "$tmp/reader" ;;
    esac
    mv -f "$tmp/reader" ".build/$name"
}
pack_join_reader join-bounded --bounded
pack_join_reader zeroduck-joins --buffered
# The buffered and bounded controls have equal sizes and distinct digests.
[[ $(shasum -a 256 < .build/zeroduck-joins | cut -d' ' -f1) == b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6 ]]
[[ $(shasum -a 256 < .build/join-bounded | cut -d' ' -f1) == 8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921 ]]
pack_join_reader zeroduck-shared
pack_join_reader zeroduck-text --text
pack_join_reader zeroduck-sparse --sparse
pack_join_reader zeroduck-adaptive --adaptive
pack_join_reader zeroduck-external --external
bash engine/sql/native/build.sh
.venv/bin/python -B tests/sql/native_layout.py
pack_join_reader zeroduck-decoder --decoder
if [[ ${1:-} == --stages ]]; then
    pack_join_reader join-fixed --hash
    pack_join_reader join-dense --dense
    pack_join_reader join-reduce --reduce
    pack_join_reader join-attribute --attribute
    pack_join_reader join-buffered --buffered
    cmp .build/join-buffered .build/zeroduck-joins
    .venv/bin/python tests/sql/compact_layout.py --negative .build/zeroduck-{shared,decoder}
fi
