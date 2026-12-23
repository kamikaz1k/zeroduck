#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p .build
tmp=$(mktemp -d .build/sql-pack.XXXXXXXX)
trap 'rm -f "$tmp/query.hex" "$tmp/reader"; rmdir "$tmp"' EXIT
cat engine/sql/reader.hex engine/sql/frontend.hex >"$tmp/query.hex"
.tools/zero pack --file "$tmp/query.hex" --out "$tmp/reader" --executable
.venv/bin/python tests/sql/layout.py "$tmp/reader"
mv -f "$tmp/reader" .build/zeroduck-sql
