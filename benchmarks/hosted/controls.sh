#!/bin/bash
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
export LC_ALL=C PYTHONUNBUFFERED=1
W=$(cat .build/hosted-work)
python3 -m pip install --disable-pip-version-check --no-cache-dir --target .build/py \
  --only-binary=:all: --require-hashes -r benchmarks/hosted/requirements.txt
args=()
if [[ $EXPERIMENT == spacing ]]; then
  source=--spacing
  args+=(--spacing)
  catalog=spacing
else
  curl -fsSL --retry 3 --proto '=https' --proto-redir '=https' \
    https://archive.ics.uci.edu/static/public/235/individual%2Bhousehold%2Belectric%2Bpower%2Bconsumption.zip \
    -o .build/meter.zip
  source=.build/meter.zip
  catalog=catalog
fi
PYTHONPATH=$PWD/.build/py python3 -B benchmarks/hosted/fixtures.py "$source" /store/parquet/controls
diff -u "benchmarks/hosted/$catalog.json" /store/parquet/controls/catalog.json
exec sudo systemd-run --quiet --pipe --wait --collect --working-directory=/store/parquet \
  --uid="$(id -u)" --gid="$(id -g)" -p CPUQuota=400% -p CPUQuotaPeriodSec=100ms \
  -p AllowedCPUs=0-3 -p MemoryMax=5G -p MemorySwapMax=0 -p PrivateNetwork=yes \
  /usr/bin/env W="$W" HOME="$W/home" LC_ALL=C TZ=UTC OPENBLAS_NUM_THREADS=1 \
  /usr/bin/python3 -B -S "$PWD/benchmarks/single_node/controls.py" --collect "$PWD/.build/hosted" "${args[@]}"
