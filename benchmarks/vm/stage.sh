#!/bin/bash
set -euo pipefail
if [[ $1 == apple ]]; then
  cd /store/parquet
  mkdir -p hits
  cp -n /host/hits/*.parquet hits/
else
  cd /tmp
  mkdir -p parquet
  cd parquet
fi
mkdir -p taxi decode projected
cp -n /host/taxi/*.parquet taxi/
cp -n /host/decode/*.parquet decode/
cp -n /binset/projected/*.parquet projected/
cp /binset/{table,duckdb} .
sync -f .
if [[ $1 == apple ]]; then
  cp /inputs/files.sha256 manifest
else
  grep -v '  hits/' /inputs/files.sha256 >manifest
fi
sha256sum -c --quiet manifest
echo "verified $(wc -l <manifest) files"
sha256sum table duckdb
./duckdb --version
df -hT .
