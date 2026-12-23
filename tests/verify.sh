#!/bin/bash
# Keep the proof toolchain separate from the reader and its normal build.
set -euo pipefail
cd "$(dirname "$0")/.."
exec .venv/bin/python -u verification/run.py "$@"
