#!/bin/bash
# Check a staged release on the persistent Apple guest. No latency collection.
set -euo pipefail
cd "$(dirname "$0")/../.."
reader=${READER:?Set READER to the staged version}
[[ $reader =~ ^v[0-9]+$ ]]
dest=${1:?Supply an output folder}
mkdir -p "$dest"
g=benchmarks/vm/guests.sh
exe=.build/runtime-bin/$reader
test -x "$exe"
scratch=$(mktemp -d .build/release-check.XXXXXXXX)
trap 'rm -rf "$scratch"' EXIT
.tools/zero pack --file "engine/table-$reader.hex" --out "$scratch/expected" --executable >/dev/null
cmp "$scratch/expected" "$exe"
hash=$(shasum -a 256 "$exe" | cut -d' ' -f1)
duck=d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627
run() {
  local script=$1 suffix=$2 output kind=log
  shift 2
  case $script in key_check|scan_groups|pair_check) kind=csv ;; esac
  output="$dest/$reader-$suffix"
  echo "$reader $script"
  test ! -e "$output.$kind" && test ! -e "$output.err" || {
    echo "Use a fresh directory to preserve $output" >&2
    exit 1
  }
  "$g" apple env READER="$reader" READERS="$reader" bash "/scripts/vm/$script.sh" "$@" \
    >"$output.$kind" 2>"$output.err" || {
      tail -4 "$output.$kind" >&2
      tail -6 "$output.err" >&2
      exit 1
    }
  test -s "$output.$kind"
  grep -q "$hash" "$output.$kind" "$output.err"
  grep -q "$duck" "$output.$kind" "$output.err"
  tail -1 "$output.$kind"
}
# Per-script prerequisites are described in benchmarks/vm/README.md.
run rank_check collisions
run short_check short "$reader"
run set_check sets "$reader"
run int_check integer "$reader"
run masked_check masked "$reader"
run page_check pages
if ((10#${reader#v} >= 47)); then
  run page_order_check order "$reader"
  run cover_check bytemutations "$reader"
  run reservation_check reservations "$reader"
fi
run id_check ids
run balance_check balance
run chain_check helpers
run device_check device
run reducer_check reducers
run fanout_check fanout "$reader"
run arena_check arena "$reader"
run span_check spans "$reader"
run large_check large "$reader"
run scan_groups filtered
run key_check keys
run pair_check pairs "$reader"
run rank_real rankings "$reader"
echo "$reader $hash passed all guest checks"
