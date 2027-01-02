#!/bin/bash
# In a new disposable guest directory. The optional arguments point to the
# host's read-only prepared files, TPC-H sample and a local DuckDB CLI.
set -euo pipefail
export LC_ALL=C
prepared=${1:-/inputs/stream}
sample=${2:-/inputs/tpch-small}
db=${3:-/store/parquet/duckdb}
if [[ -e stream || -e app || -e many || -e duckdb ]]; then
    echo 'Use a fresh guest directory.' >&2
    exit 2
fi
mkdir -p temp sf1 window wide bounds
cp "$prepared"/reader stream
cp "$sample"/sql baseline
cp -R "$prepared"/{app,qa} .
mkdir -p app/.build
cp stream app/.build/zeroduck-stream
cp "$prepared"/local app/.build/zeroduck-stream-wide
cp "$prepared"/many.{scalar,paths,json,group} .
tar xzf "$prepared"/many.tar.gz
{ echo 65537; printf '%s\n' many/*/*.parquet; } > many.sorted
ln -s "$db" duckdb
for dir in sf1 window wide bounds; do
    cp "$sample"/"$dir"/*.parquet "$dir"/
    printf '%s\n' "$dir"/*.parquet > "$dir.list"
    { wc -l < "$dir.list"; cat "$dir.list"; } > "$dir.paths"
done
cp bounds/nulls.parquet p
for n in 65535 65536 1000000; do
    awk -v n="$n" 'BEGIN {print n; for (i=0;i<n;i++) print "p"}' >"p$n"
done
sha256sum stream baseline duckdb
./duckdb -version
