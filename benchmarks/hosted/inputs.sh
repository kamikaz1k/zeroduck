#!/bin/bash
# Run once per VM. No cache, downloads, generation, or hashing inside timed intervals.
set -euo pipefail
export LC_ALL=C PYTHONUNBUFFERED=1
[[ $(uname -sm) == "Linux aarch64" && ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
W=$(cat .build/hosted-work)
out=$PWD/.build/hosted
python3 -c "import sys; assert sys.version_info[:2]==(3,12)"
python3 -m pip install --disable-pip-version-check --no-cache-dir --target .build/py \
  --only-binary=:all: --require-hashes -r benchmarks/hosted/requirements.txt
export PYTHONPATH=$PWD/.build/py
curl -fsSL --retry 3 --proto '=https' --proto-redir '=https' \
  https://extensions.duckdb.org/v2.0.1/linux_arm64/tpch.duckdb_extension.gz \
  | gzip -dc > .build/tpch.duckdb_extension
echo "3b7b0d85ef8686ba2b39796ca12dbf8297f975784345f23485e2dd26c28a5c10  .build/tpch.duckdb_extension" | sha256sum -c -

echo "Preparing generated and public inputs"
python3 benchmarks/lineitem.py > "$out/lineitem.log"
mkdir /tmp/holdout
mv .build/real/sf10/balanced /tmp/holdout/balanced
grep '/balanced/' benchmarks/results/arm-scan/apple-holdout.sha256 | sha256sum -c -
python3 tests/join_scale.py > "$out/scale.log"
python3 benchmarks/sql/joins/tpch.py > "$out/tpch.log"
python3 benchmarks/sql/joins/fixtures.py "$W/joins" > "$out/fixtures.sha256"
diff -u benchmarks/results/sql-joins/timings/fixtures.sha256 "$out/fixtures.sha256"
echo 'All 60 join fixture hashes verified'
python3 benchmarks/hits_data.py > "$out/hits.tsv"
(cd .build/real && grep '  hits/' ../../benchmarks/results/vm/files.sha256 | sha256sum -c --quiet -)
echo 'All 100 original ClickBench partitions verified'
python3 benchmarks/public_data.py --sql-only > "$out/projection.tsv"
python3 tests/project_strings.py
mv .build/real/yellow_narrow /store/parquet/taxi
mv .build/real/hits /store/parquet/
mv .build/real/{hits_narrow,projected-snappy} /tmp/holdout/
df -h .
