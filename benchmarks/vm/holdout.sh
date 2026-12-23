#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
mkdir -p .build/vm-input/holdout
cp -R .build/real/{hits_narrow,projected-snappy,sf10/balanced} .build/vm-input/holdout/
if [[ -f .build/real/stress/shared-plain-0.parquet ]]; then
  cp -R .build/real/stress .build/vm-input/holdout/
fi
if [[ -f .build/real/reuse/runs-0.parquet ]]; then
  cp -R .build/real/reuse .build/vm-input/holdout/
fi
if [[ -f .build/real/filtered/hot-0.parquet ]]; then
  mkdir -p .build/vm-input/holdout/filtered
  cp .build/real/filtered/{hot,dict}-*.parquet .build/vm-input/holdout/filtered/
fi
"$g" "$1" bash -ec '
  mkdir -p /tmp/holdout
  cp -R /inputs/holdout/* /tmp/holdout/
  sha256sum /tmp/holdout/*/*.parquet' >"$2/$1-holdout.sha256"
