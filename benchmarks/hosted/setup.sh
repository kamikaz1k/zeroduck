#!/bin/bash
# For a fresh disposable GitHub-hosted Linux ARM64 VM only.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && $(uname -sm) == "Linux aarch64" ]]
export LC_ALL=C
mkdir -p .build/{hosted,binset,real/hits}
{
  echo "commit=$GITHUB_SHA run=$GITHUB_RUN_ID attempt=$GITHUB_RUN_ATTEMPT image=$ImageVersion"
  date -u
  uname -srm
  lscpu
  echo "nproc $(nproc)"
  getconf PAGESIZE
  df -h . /tmp /dev/shm
  head -5 /proc/meminfo
  head -1 /proc/stat
  for f in /sys/fs/cgroup/{cpu,memory}.max; do
    if [[ -r $f ]]; then echo "$f $(cat "$f")"; fi
  done
} | tee .build/hosted/machine.txt
bash examples/setup.sh
bash engine/sql/join/source.sh > .build/shared.hex
.tools/zero pack --file .build/shared.hex --out .build/binset/sql-compact --executable
.tools/zero pack --file benchmarks/monotonic.hex --out .build/binset/monotonic --executable
.tools/zero pack --file engine/table.hex --out .build/binset/v47 --executable
curl -fsSL --retry 3 --proto '=https' --proto-redir '=https' \
  https://github.com/duckdb/duckdb/releases/download/v2.0.1/duckdb-cli-linux-arm64.tar.gz -o .build/duckdb.tar.gz
echo "84e37891fcc45c887e30220f51a4914995cd8174139e87f8efd311ac83c956a7  .build/duckdb.tar.gz" | sha256sum -c -
tar xzf .build/duckdb.tar.gz -C .build/real duckdb
sha256sum -c - <<'SUMS'
16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63  .build/binset/sql-compact
28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e  .build/binset/v47
925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0  .build/binset/monotonic
d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627  .build/real/duckdb
SUMS
.build/real/duckdb -csv -c "SELECT version(), current_setting('threads'), current_setting('memory_limit'); PRAGMA platform;"
# Preserve the absolute SQL text, including /store/parquet, from the release.
sudo ln -sT "$PWD/benchmarks" /scripts
sudo ln -sT "$PWD/.build/binset" /binset
sudo mkdir /store
sudo ln -sT "$PWD/.build/real" /store/parquet
