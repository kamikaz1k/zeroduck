#!/bin/bash
# Print archived tables without rerunning the engine.
set -euo pipefail
cd "$(dirname "$0")/../.."
d=benchmarks/results/probes
triples() { .venv/bin/python benchmarks/compare_sets.py "$@"; }
heading() { printf '\n## %s\n\n' "$1"; }
echo '# Distinct read benchmarks'
echo
echo '[Study and methodology](README.md) · Seven measured rounds with one warmup. Times are medians in milliseconds. Speedups are medians of paired ratios. Values above one favor the candidate.'
heading 'Final reader against DuckDB 2.0.1'
.venv/bin/python benchmarks/column_report.py "$d"/final-columns{Distinct100,DistinctGroups100,Distinct,DistinctGroups,DistinctPasses,DistinctGroupsPasses}.csv
heading 'Combined run skipping and pair tags against v23'
echo 'The combined checkpoint precedes partitioned frequency support. The control has the same four-probe policy. All cases in this table use a single pass.'
echo
triples "$d"/table-columns{Distinct100,DistinctGroups100,Distinct,DistinctGroups,Reuse}.csv
heading 'Repeated values only against v23'
triples "$d"/run-set-columns{Distinct100,DistinctGroups100,Distinct,DistinctGroups}.csv
heading 'Pair tags only against v23'
triples "$d"/tag-set-columns{DistinctGroups100,DistinctGroups}.csv
heading 'Preparing the first 32 MiB of slots against v23'
triples "$d"/touch-set-columns{Distinct,DistinctGroups}.csv
heading 'Baseline worker profile'
echo 'Eight workers summed over one run. When two sets appear for one query, the CPU and fault columns repeat the total for the whole query. Both lookup and reservation counts come from a separate instrumented run.'
echo
.venv/bin/python benchmarks/probes/report.py "$d/base.csv"
