#!/bin/bash
# Run once per VM. No cache, downloads, generation, or hashing inside timed intervals.
set -euo pipefail
export LC_ALL=C PYTHONUNBUFFERED=1
[[ $(uname -sm) == "Linux aarch64" && $GITHUB_ACTIONS == true ]]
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
ln -sT "$PWD/.build/real/sf10/balanced" /tmp/holdout/balanced
grep '/balanced/' benchmarks/results/arm-scan/apple-holdout.sha256 | sha256sum -c -
python3 tests/join_scale.py > "$out/scale.log"
python3 benchmarks/sql/joins/tpch.py > "$out/tpch.log"
mkdir .build/stage
python3 benchmarks/sql/joins/fixtures.py .build/stage > .build/stage/fixtures.sha256
cp .build/stage/fixtures.sha256 "$out/"
diff -u benchmarks/results/sql-compact/direct/fixtures.sha256 "$out/fixtures.sha256"
echo 'All 60 join fixture hashes verified'
python3 benchmarks/hits_data.py > "$out/hits.tsv"
(cd /store/parquet && grep '  hits/' /scripts/results/vm/files.sha256 | sha256sum -c --quiet -)
echo 'All 100 original ClickBench partitions verified'
python3 benchmarks/public_data.py --sql-only > "$out/projection.tsv"
python3 tests/project_strings.py
ln -sT yellow_narrow .build/real/taxi
for dir in hits_narrow projected-snappy; do
  ln -sT "$PWD/.build/real/$dir" "/tmp/holdout/$dir"
done
(cd /store/parquet && bash /scripts/sql/check_inputs.sh) > "$out/inputs.log" || {
  grep -v ': OK$' "$out/inputs.log"; exit 1;
}
echo 'All 140 single-table file hashes verified'
df -h .
