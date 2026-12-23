#!/bin/bash
# Use the independently authored SIGPROF builds only for sampling.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/profile-run.XXXXXX)
echo "Writing results to $out"
versions=(v8 v10)
if [[ ${1:-} == varied || ${1:-} == selectivity ]]; then versions=(v10 v12); fi
for version in "${versions[@]}"; do
  suffix=-$version
  if [[ $version == v8 ]]; then suffix=''; fi
  .tools/zero pack --file engine/table-$version.hex --out .build/control-$version --executable
  .tools/zero pack --file "benchmarks/sampler$suffix.hex" --out .build/profile-$version --executable
  # The entry jump, ELF sizes and appended timer are the only differences.
  .venv/bin/python - "$version" <<'PY'
import sys
from pathlib import Path
v=sys.argv[1]
a,b=(Path(f'.build/{name}-{v}').read_bytes() for name in ('control','profile'))
assert a[:96]==b[:96] and a[112:120]==b[112:120] and a[124:]==b[124:len(a)]
assert len(b)==len(a)+120
PY
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=64m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash /scripts/profile_trials.sh "$version" "${1:-}" >"$out/$version.pc"
  .venv/bin/python benchmarks/pc_report.py "$out/$version.pc"
done
