#!/bin/bash
# Check both shipped entry points in the Apple guest after all timed calls.
set -euo pipefail
cd "$(dirname "$0")/../.."
bash tests/sql/layout.sh >/dev/null
mkdir -p .build/vm-input
client=$(mktemp -d .build/vm-input/sql-cli.XXXXXXXX)
trap 'rm -rf "$client"' EXIT
chmod 755 "$client"
mkdir -p "$client/engine/sql"
cp table zeroduck "$client/"
cp engine/repl.sh "$client/engine/"
cp engine/sql/{reader,frontend}.hex "$client/engine/sql/"
cp .build/zeroduck-sql "$client/reader"
benchmarks/vm/guests.sh apple bash /scripts/sql/cli_guest.sh "/inputs/${client##*/}"
