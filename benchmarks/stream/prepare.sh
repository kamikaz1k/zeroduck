#!/bin/bash
# Use the checked host build. Recreate the guest entry point without copying
# a compiler, a Python interpreter or a second implementation into the guest.
set -euo pipefail
cd "$(dirname "$0")/../.."
dest=.build/vm-input/stream
bash engine/sql/stream/build.sh --check
mkdir -p "$dest/app"/{engine/sql/stream,.build}
cp .build/zeroduck-stream "$dest/reader"
cp .build/zeroduck-stream-wide "$dest/local"
cp zeroduck "$dest/app/"
cp engine/repl.sh "$dest/app/engine/"
cp engine/sql/stream/{build,launch}.sh "$dest/app/engine/sql/stream/"
.venv/bin/python -B benchmarks/stream/fixtures.py
.venv/bin/python -B benchmarks/stream/many.py
