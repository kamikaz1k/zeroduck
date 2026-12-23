#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
pack() { .tools/zero pack --file "engine/$1.hex" --out ".build/$2" --executable; }
tests/layout.sh
.venv/bin/python tests/double.py
.venv/bin/python tests/table_fixtures.py
.venv/bin/python tests/rank_ties.py
.venv/bin/python tests/table_damage.py
runner=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
        --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro"
        -v "$PWD/benchmarks:/scripts:ro" -w /bench)
"${runner[@]}" rust:1.90-slim-bookworm bash /scripts/table_check.sh
"${runner[@]}" rust:1.90-slim-bookworm bash /scripts/table_damage.sh
# Keep the fixtures and executable read-only. Only the rank oracle needs
# a writable directory for its tiny output and negative controls.
"${runner[@]}" --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777 \
  rust:1.90-slim-bookworm bash /scripts/vm/tie_check.sh
case ${1:-} in
  '') exit 0 ;;
  table) driver=table_trials; pack table-v1 measured ;;
  advanced) driver=advanced; pack table-v2 advanced ;;
  parallel) driver=parallel; pack table-v3 parallel ;;
  group) driver=group; pack table-v4 group ;;
  final) driver=group; pack table-v5 group ;;
  codecs) report_mode=codecs; driver=parallel; pack table-v7 parallel ;;
  current) driver=group; pack table group ;;
  *) echo 'Usage: benchmarks/table.sh [table|advanced|parallel|group|final|codecs|current]' >&2; exit 2 ;;
esac
pack query query
archive=duckdb-cli-linux-arm64.tar.gz
if [[ ! -f .build/$archive ]]; then
  gh release download v2.0.1 -R duckdb/duckdb -p "$archive" -D .build
fi
tar -xzf ".build/$archive" -C .build duckdb
out=$(mktemp -d ".build/$1-run.XXXXXX")
echo "Writing results to $out"
"${runner[@]}" --mount type=volume,destination=/tmp rust:1.90-slim-bookworm bash "/scripts/$driver.sh" "$1" >"$out/runs.csv" 2>"$out/runs.log"
if [[ $1 == table ]]; then
  .venv/bin/python benchmarks/table_summary.py "$out"
else
  .venv/bin/python benchmarks/report.py "${report_mode:-$driver}" "$out"
fi
