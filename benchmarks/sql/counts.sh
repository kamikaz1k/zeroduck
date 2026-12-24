#!/bin/bash
# Host driver. Requires the staged bench.sh guest, v47 and timer.
set -euo pipefail
cd "$(dirname "$0")/../.."
stage=${1:-all}
[[ $stage == all || $stage == pack || $stage == repeat || $stage == first ]]
bin=.build/runtime-bin
mkdir -p "$bin"
out=${2:-$(mktemp -d .build/counts.XXXXXXXX)}
mkdir -p "$out"
echo "$out"
[[ ! -e "$out/$stage-pack.log" ]]
copy=$(mktemp -d .build/count-pack.XXXXXXXX)
trap 'rm -f "$copy"/sql-{across,scalar,visit,counts}.hex; rmdir "$copy"' EXIT
pack() {
  .tools/zero pack --file "$1" --out "$bin/$2" --executable
}
# Concatenate the complete hand-written source files unchanged. No code generation.
{
  bash tests/sql/layout.sh
  cp .build/zeroduck-sql "$bin/sql-release"
  for label in across scalar visit counts; do
    cat "experiments/sql-$label.hex" engine/sql/frontend.hex >"$copy/sql-$label.hex"
    pack "$copy/sql-$label.hex" "sql-$label"
  done
  pack experiments/sql-separated.hex sql-separated
  pack experiments/sql-visits.hex sql-visits
  pack verification/reader/exit.hex control-across
  pack verification/reader/pair.hex control-pair
} >"$out/$stage-pack.log"
if [[ $stage == pack ]]; then exit 0; fi
vm=(benchmarks/vm/guests.sh apple bash)
"${vm[@]}" -n /scripts/sql/bench.sh
series() {
  local tag=$1 design=$2 rounds=$3 reader=$4 prefix direction key
  for direction in forward reverse; do
    key="$tag$direction"
    prefix="$out/$key"
    [[ ! -e $prefix.csv && ! -e $prefix.log ]]
    echo "Starting $key"
    .venv/bin/python benchmarks/vm/host_memory.py "$prefix-host.csv" "$key" \
      "${vm[@]}" /scripts/sql/bench.sh "$reader" archive "$design" "$direction" "$rounds" \
        >"$prefix.csv" 2>"$prefix.log"
    tail -1 "$prefix.log"
  done
}
if [[ $stage != repeat ]]; then
  [[ ! -e $out/separated.csv && ! -e $out/visits.csv ]]
  "${vm[@]}" /scripts/sql/bench.sh sql-separated archive check forward 0 \
    >"$out/separated.csv" 2>"$out/separated.log"
  "${vm[@]}" /scripts/sql/visits.sh >"$out/visits.csv" 2>"$out/visits.log"
  series "" aggregate 24 sql-release
  series all- counts 12 sql-counts
fi
if [[ $stage != first ]]; then
  series carry- carry 24 sql-release
  series reached- reached 48 sql-counts
fi
