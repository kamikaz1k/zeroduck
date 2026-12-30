#!/bin/bash
# Run inside Linux AArch64, with scratch space on a sparse-file filesystem.
# Keep only the small CSV files. The caller chooses an unused output path.
set -euo pipefail
export LC_ALL=C
suite=$(cd "$(dirname "$0")" && pwd)
data=${1:-/inputs/tpch-small}
out=${2:?supply an unused output directory for the CSVs}
mkdir "$out"
out=$(cd "$out" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cp -R "$data"/{ingest64,backfill64,sql,tree-probe,tree-ids,tree-sql,tree-local,sf1,wide,window,errors,bounds,depth,changes,post,unsupported.parquet} "$scratch/"
cd "$scratch"
sha256sum -c "$suite/../results/tpch/images.sha256"
bash "$suite/admit.sh"
[[ $(/store/parquet/duckdb --version) == v2.0.1* ]]
cc -O2 -o meter "$suite/../movielens/meter.c"
cc -O2 -o measure "$suite/measure.c"
{
    echo 'case,elapsed_ns,user_us,system_us,peak_kib'
    bash "$suite/native-check.sh"
    bash "$suite/guest-check.sh" >&2
    bash "$suite/window-check.sh" >&2
    bash "$suite/guest-check.sh" timing
} >build.csv
{
    echo 'dataset,round,mode,key,elapsed_ns,probe_ns'
    ./measure sf1 8 sf1/*.parquet
    ./measure wide 8 wide/*.parquet
    ./measure window 8 window/*.parquet
} >queries.csv
[[ $(wc -l <queries.csv) == 961 && $(wc -l <build.csv) == 28 ]]
cp build.csv queries.csv "$out/"
echo "Passed. Times are in $out"
