#!/bin/bash
# Prepare original files with public.sh full and lineitem.py first.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/prejoin.XXXXXX)
echo "Writing results to $out"
git -C .build/parquet-testing rev-parse HEAD >"$out/apache-revision.txt"
benchmarks/table.sh >"$out/checks.log"
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
for v in v13 v14; do
  .tools/zero pack --file "engine/table-$v.hex" --out ".build/control-$v" --executable
  .tools/zero pack --file "benchmarks/sampler-$v.hex" --out ".build/profile-$v" --executable
  .venv/bin/python - "$v" <<'PY'
import sys
from pathlib import Path
a,b=[Path('.build/'+name+'-'+sys.argv[1]).read_bytes() for name in ('control','profile')]
assert a[:96]==b[:96] and a[112:120]==b[112:120] and a[124:]==b[124:len(a)]
assert len(b)==len(a)+120
PY
  run /scripts/profile_trials.sh "$v" prejoin >"$out/$v.pc"
  .venv/bin/python benchmarks/pc_report.py "$out/$v.pc" >"$out/$v.log"
done
cmp .build/control-v14 .build/table
for v in lookup inline; do
  .tools/zero pack --file "experiments/$v.hex" --out ".build/$v" --executable
done
run /scripts/prejoin_memory.sh >"$out/memory.csv"
run /scripts/apache.sh >"$out/final.tsv"
.venv/bin/python tests/check_apache.py "$out/final.tsv"
for mode in final claims; do
  arg=cache-prejoin-final
  if [[ $mode == claims ]]; then arg=cache-claims; fi
  run /scripts/paired.sh "$arg" >"$out/$mode.csv" 2>"$out/$mode.log"
  .venv/bin/python benchmarks/prejoin_report.py "$out/$mode.csv"
done
