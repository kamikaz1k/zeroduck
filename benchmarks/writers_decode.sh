#!/bin/bash
# Requires the 100 original shards, local DuckDB CLI, packer and ARM64 Docker image.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/writers-decode.XXXXXX)
echo "Results in $out"
box=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
     --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
     -w /bench --pids-limit=128 --mount type=volume,destination=/tmp --memory=5g --memory-swap=5g rust:1.90-slim-bookworm)
trial() {
  local name=$1 suite=$2 job=$3
  shift 3
  "${box[@]}" env "$@" bash /scripts/join_trials.sh "$job" "$suite" >"$out/$name.csv" 2>"$out/$name.log"
  if [[ $job == time ]]; then
    .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv" | tee "$out/$name.md"
  fi
}
bash benchmarks/table.sh >"$out/validation.log" 2>&1
tail -5 "$out/validation.log"
"${box[@]}" bash /scripts/writer_check.sh >"$out/variants.csv"
"${box[@]}" bash /scripts/apache.sh >"$out/apache.tsv"
.venv/bin/python tests/check_apache.py "$out/apache.tsv"
.venv/bin/python benchmarks/writer_data.py >"$out/inputs.log"
.venv/bin/python benchmarks/filtered_data.py
.venv/bin/python benchmarks/decode_data.py >"$out/inputs.csv"
.tools/zero pack --file benchmarks/sampler-v31.hex --out .build/profile31 --executable >/dev/null
trial reports columnsDistinctGroupsReports time COMPARE_READER=v30
trial views columnsPageViews time COMPARE_READER=v30
trial metadata columnsWriter time
trial times columnsDecode time
trial volume columnsDecode time STAGE=1
trial profile columnsDecode profile STAGE=1
trial groups columnsDecode time STAGE=1 SCHEDULE=groups
.venv/bin/python benchmarks/filtered_report.py "$out/profile.csv" decode | tee "$out/profile.md"
.tools/zero pack --file experiments/snappy-copy.hex --out .build/snappy-copy --executable >/dev/null
copy=(STAGE=1 DECODE_READER=snappy-copy COMPARE_READER=table CODECS=SNAPPY OPERATIONS=count)
trial copy columnsDecode time "${copy[@]}"
trial copy-reports columnsDistinctGroupsReports time PRED_READER=snappy-copy COMPARE_READER=table
trial holdouts columnsCopy time COMPARE_READER=table
trial copy-groups columnsDecode time "${copy[@]}" SCHEDULE=groups
trial holdouts-volume columnsCopy time COMPARE_READER=table STAGE=1
for run in repeat third; do
  trial "taxi-$run" columnsCopy time TAXI_ONLY=1 COMPARE_READER=table
done
trial ranked columnsDecode time STAGE=1 SCHEDULE=groups DECODE_READER=snappy-copy COMPARE_READER=table CODECS=SNAPPY OPERATIONS=group
trial reports-full columnsDistinctGroupsReports all
trial decode-full columnsDecode all STAGE=1
