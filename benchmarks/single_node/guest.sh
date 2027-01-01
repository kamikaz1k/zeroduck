#!/bin/bash
# One guest entry for the full series. Stdout is reserved for the receipt archive.
set -euo pipefail
cd /store/parquet
export W
W=$(mktemp -d /tmp/zd-node-run.XXXXXXXX)
export HOME="$W/home" LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1
py=/inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
scripts=/scripts/single_node
mkdir -p "$HOME" "$W/tmp" "$W/results"
finish() {
  status=$?
  trap - EXIT
  tar -C "$W/results" -cf - . || status=1
  rm -rf -- "$W"
  exit "$status"
}
trap finish EXIT
cp -R "$1"/. "$W"/
cp ./duckdb "$W/"
(cd "$W" && sha256sum --quiet -c release.sha256)
cc -std=c11 -O2 -Wall -Wextra -Werror -o "$W/measure" "$scripts/measure.c"
run() {
  local name=$1 script=$2
  shift 2
  echo "Measuring $name" >&2
  "$py" -B -S "$scripts/$script" "$@" > "$W/results/$name.jsonl"
}
echo 'Checking images and Parquet contents' >&2
"$py" -B -S "$scripts/inventory.py" > "$W/results/inventory.json"
if [[ $2 == smoke ]]; then
  run smoke-start collect.py startup --rounds 24 --cpus 1
  run smoke-read collect.py queries --rounds 6 --cpus 8 --only taxi
  printf '{"startup":1,"taxi":1}\n' > "$W/rows.json"
  run smoke-open resident.py --rounds 6 --cpus 8 --only startup taxi
  run smoke-entry entrypoint.py --rounds 4 --only taxi
  run smoke-extra collect.py extra --rounds 6 --cpus 8 --only check-os
  exit
fi
run start72 collect.py startup --rounds 72 --cpus 1
run all8 collect.py queries --rounds 12 --cpus 8
run all1 collect.py queries --rounds 6 --cpus 1
"$py" -B -S - "$W" <<'PY'
from pathlib import Path
import sys,json
p=Path(sys.argv[1])
rows={r['key']:r['rows'] for stem in ('start72','all8')
      for r in map(json.loads,(p/'results'/(stem+'.jsonl')).read_bytes().splitlines())
      if r['event']=='checked'}
assert len(rows)==37
(p/'rows.json').write_text(json.dumps(rows))
PY
run open8 resident.py --rounds 6 --cpus 8
run entry8 entrypoint.py --rounds 8
run extra8 collect.py extra --rounds 6 --cpus 8
