#!/bin/bash
# Publish a single Linux ARM64 executable. The build host may be different.
set -euo pipefail
cd "$(dirname "$0")/../../.."
(( $# == 0 )) || exit 2
[[ -x .tools/zero ]] || { echo 'Run bash examples/setup.sh --native first.' >&2; exit 2; }
mkdir -p bin
tmp=$(mktemp -d bin/.pack.XXXXXXXX)
trap 'rm -f "$tmp/cli.hex" "$tmp/reader"; rmdir "$tmp"' EXIT
bash engine/sql/native/source.sh >"$tmp/cli.hex"
.tools/zero pack --file "$tmp/cli.hex" --out "$tmp/reader" --executable
mv -f "$tmp/reader" bin/zeroduck
