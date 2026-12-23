#!/bin/bash
# One client, four requests, one experimental ZeroLang process.
# The shell only supplies arguments and transport. Run from any directory.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
source benchmarks/vm/channel_client.sh
mkdir -p .build
work=$(mktemp -d "$PWD/.build/session-example.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
reader="$work/reader"
.tools/zero pack --file experiments/channel-idle.hex --out "$reader" --executable >&2
file="$PWD/examples/orders.parquet"
if [[ $(uname -sm) == 'Linux aarch64' ]]; then
  run=("$reader")
else
  run=(docker run --rm -i --platform linux/arm64 --network none --read-only
       --cap-drop=ALL --security-opt=no-new-privileges --user 65534:65534
       -v "$reader:/reader:ro" -v "$file:/orders.parquet:ro"
       rust:1.90-slim-bookworm /reader)
  file=/orders.parquet
fi
{
  channel_frame customer_id ge 1000 amount @ "$file"
  channel_frame region starts_with :C amount @ "$file"
  channel_frame --by region region starts_with : customer_id '+#d10' "$file"
  channel_frame customer_id ge 1000 amount @ "$file"
} | "${run[@]}"
