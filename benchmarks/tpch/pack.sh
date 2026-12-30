#!/bin/bash
# Offline study images. Leave the normal REPL and SQL binary alone.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=.build/vm-input/tpch-small
mkdir -p "$out"
pack() {
    .tools/zero pack --file "$1" --out "$out/$2" --executable >/dev/null
}
pack engine/index/ingest64.hex ingest64
bash engine/index/page-source.sh keys64 >.build/tpch-backfill.hex
pack .build/tpch-backfill.hex backfill64
for mode in sql probe ids local; do
    bash engine/index/tree64-source.sh "$mode" >".build/tpch-$mode.hex"
    pack ".build/tpch-$mode.hex" "tree-$mode"
done
bash engine/sql/join/source.sh --buffered |
    awk -f engine/sql/join/compact/copy.awk - engine/sql/join/compact/{common,shared}.hex >.build/tpch-default.hex
pack .build/tpch-default.hex sql
