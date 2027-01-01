#!/bin/bash
# One VM and one child cgroup for all engines. No network needed in this step.
set -euo pipefail
if [[ ${1:-} != inside ]]; then
  [[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
  W=$(cat .build/hosted-work)
  exec sudo systemd-run --quiet --pipe --wait --collect --working-directory=/store/parquet \
    --uid="$(id -u)" --gid="$(id -g)" -p CPUQuota=400% -p CPUQuotaPeriodSec=100ms \
    -p AllowedCPUs=0-3 -p MemoryMax=5G -p MemorySwapMax=0 -p PrivateNetwork=yes \
    /usr/bin/env W="$W" ROOT="$PWD" RUN="$GITHUB_RUN_ID" ATTEMPT="$GITHUB_RUN_ATTEMPT" \
    REV="$GITHUB_SHA" IMAGE="$ImageVersion" RUNNER="$RUNNER_ENVIRONMENT" \
    /bin/bash "$PWD/benchmarks/hosted/measure.sh" inside "${1:-full}"
fi
export HOME="$W/home" LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$ROOT/benchmarks/single_node"
out="$ROOT/.build/hosted"
python3 -B -S - > "$out/host.json" <<'PY'
import json, os, subprocess
from collect import CAP, read_env
from audit import check_host
info = dict(line.split(":",1) for line in subprocess.check_output(["lscpu"],text=True).splitlines()
            if ":" in line)
v = os.environ
host=dict(run=int(v['RUN']), attempt=int(v['ATTEMPT']), commit=v["REV"], image=v["IMAGE"],
          runner=v["RUNNER"], label="ubuntu-24.04-arm", allowed=sorted(os.sched_getaffinity(0)),
          swap=int((CAP/"memory.swap.max").read_text()), model=info["Model name"].strip())
check_host(host)
policy=read_env()
if policy["cpu_max"]!=["400000","100000"] or policy["memory"]!=5*2**30:
    raise ValueError(policy)
print(json.dumps(host))
PY
cat "$out/host.json"
run() {
  local name=$1 script=$2
  shift 2
  echo "Measuring $name" >&2
  python3 -B -S "$ROOT/benchmarks/single_node/$script" "$@" > "$out/$name.jsonl"
}
if [[ $2 == smoke ]]; then
  python3 -B -S "$ROOT/benchmarks/single_node/collect.py" startup --cpus 1 --rounds 24 > /dev/null
  exit
fi
python3 -B -S "$ROOT/benchmarks/single_node/inventory.py" > "$out/inventory.json"
python3 -B -S - "$out" <<'PY'
from audit import check_inventory
from pathlib import Path
import json, sys
inv = json.loads((Path(sys.argv[1])/"inventory.json").read_bytes())
check_inventory(inv, True, 4)
print("Verified",len(inv["files"]),"Parquet files and",len(inv["cases"]),"SQL and input bindings")
PY
run start72 collect.py startup --rounds 72 --cpus 1
run all4 collect.py queries --rounds 12 --cpus 4
run all1 collect.py queries --rounds 6 --cpus 1
python3 -B -S - "$out" "$W" <<'PY'
from pathlib import Path
import sys,json
rows={r['key']:r['rows'] for stem in ('start72','all4')
      for r in map(json.loads,(Path(sys.argv[1])/(stem+'.jsonl')).read_bytes().splitlines())
      if r['event']=='checked'}
if len(rows)!=37: raise ValueError("missing preflights")
(Path(sys.argv[2])/'rows.json').write_text(json.dumps(rows))
PY
run open4 resident.py --rounds 6 --cpus 4 --requests 4
run entry4 entrypoint.py --rounds 8 --cpus 4
run extra4 collect.py extra --rounds 6 --cpus 4
