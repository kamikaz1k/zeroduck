#!/bin/bash
# Run after public.sh and public.sh full. Only run on a trusted local workspace.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -sm) == 'Darwin arm64' ]]
out=$(mktemp -d .build/native.XXXXXX)
echo "Writing results to $out"
for v in darwin darwin-lookup darwin-inline darwin-v14; do
  .tools/zero pack --file "experiments/$v.hex" --out ".build/$v"
done
.venv/bin/python tests/check_darwin.py
.venv/bin/python benchmarks/mac_trials.py "$@" >"$out/paired.csv" 2>"$out/paired.log"
.venv/bin/python benchmarks/native_report.py "$out/paired.csv"
