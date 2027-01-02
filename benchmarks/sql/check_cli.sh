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
cp -R engine/sql/join "$client/engine/sql/"
cp -R engine/sql/external engine/sql/adaptive engine/sql/stream "$client/engine/sql/"
cp engine/join-by.hex "$client/engine/"
case ${ZERODUCK_SQL_READER:-default} in
  default) image=bin/zeroduck ;;
  external) image=.build/zeroduck-external ;;
  adaptive) image=.build/zeroduck-adaptive ;;
  sparse) image=.build/zeroduck-sparse ;;
  text) image=.build/zeroduck-text ;;
  shared) image=.build/zeroduck-shared ;;
  buffered) image=.build/zeroduck-joins ;;
  decoder) image=.build/zeroduck-decoder ;;
  baseline) image=.build/join-bounded ;;
  *) exit 2 ;;
esac
cp "$image" "$client/reader"
case ${1:-} in
  "") ;;
  --joins)
    mkdir "$client/data"
    .venv/bin/python benchmarks/sql/joins/fixtures.py "$client/data" > "$client/data/fixtures.sha256"
    .venv/bin/python benchmarks/sql/joins/holdout.py --manifest > "$client/holdout.tsv" ;;
  *) exit 2 ;;
esac
benchmarks/vm/guests.sh apple bash /scripts/sql/cli_guest.sh "/inputs/${client##*/}" "${1:-}" \
  "${ZERODUCK_SQL_READER:-default}" "$image"
