#!/bin/bash
set -euo pipefail
out=$1
echo '# Matched string reads'
echo
echo 'The fixed-size baseline is v15. For projections, Original and New both run the current reader on different files. Ratios are medians of paired times.'
echo
echo '## One worker, eight shards'
echo
.venv/bin/python benchmarks/reduce_report.py "$out/long-byteFixed1.csv"
echo
echo '## Eight workers, eight shards, two runs'
echo
.venv/bin/python benchmarks/reduce_report.py "$out/long-byteFixed8.csv" "$out/repeat-byteFixed8.csv"
echo
echo '## Worker PC samples'
echo
.venv/bin/python benchmarks/byte_workers.py "$out/worker.pc"
for codec in snappy none; do
  echo
  echo "## Eight workers, projected Parquet with compression set to $codec"
  echo
  .venv/bin/python benchmarks/reduce_report.py "$out/long-byteLayout$codec.csv"
done
