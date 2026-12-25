#!/bin/bash
set -euo pipefail
out=$PWD/.build/hosted
cd /store/parquet
for n in {92..99}; do
  curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 --max-time 180 \
    "https://datasets.clickhouse.com/hits_compatible/athena_partitioned/hits_$n.parquet" -o "hits/$n.parquet"
  grep -F "  hits/$n.parquet" /scripts/results/vm/files.sha256 | sha256sum -c -
done
export DUCKDB_THREADS=$(nproc)
for direction in forward reverse; do
  bash /scripts/sql/bench.sh sql-compact other pairs "$direction" 2 \
    > "$out/other-pairs-$direction.csv" 2> >(tee "$out/other-pairs-$direction.log" >&2)
done
python3 -V
curl -fsSL --retry 2 --proto '=https' --proto-redir '=https' \
  https://extensions.duckdb.org/v2.0.1/linux_arm64/tpch.duckdb_extension.gz \
  | gzip -dc > tpch.duckdb_extension
sha256sum tpch.duckdb_extension
./duckdb -c "LOAD './tpch.duckdb_extension'; CALL dbgen(sf=0.01); SELECT count(*) FROM lineitem;"
