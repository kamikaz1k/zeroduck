#!/bin/bash
# Rebuild the markdown tables from the archived raw timing files.
set -euo pipefail
cd "$(dirname "$0")/.."
d=benchmarks/results/distinct
pairs() { .venv/bin/python benchmarks/column_report.py "$@"; }
triples() { .venv/bin/python benchmarks/compare_sets.py "$@"; }
cat <<'HEADER'
# Paired Parquet trials

[Method and validation](README.md) · [Priority queue](../../../PLAN.md#priority-queue)

Each row shows seven measured trials after one warmup. Times are medians
in milliseconds. Ratios are medians of paired trials and can differ from
ratios of the displayed medians. Larger ratios favor the candidate. The
100M results were sensitive to host memory pressure.

## Current reader against DuckDB 2.0.1

HEADER
pairs "$d"/release-columns{Distinct100,Distinct,DistinctGroups,Click8,Decimal,Dates,Membership}.csv
cat <<'HEADER'

## Four probes against sixteen and DuckDB

The only differences between the two reader builds in this experiment
are the five instructions controlling the initial search length.
The release also adds INT32 DATE validation.

HEADER
triples "$d"/four-columnsDistinct{,100,Groups}.csv
cat <<'HEADER'

## Reader before the probe and date changes

HEADER
pairs "$d"/shipped-{100m,8m,groups,control,decimal}.csv
cat <<'HEADER'

## Full grouped top tens and phrase controls at the v20 checkpoint

This sweep predates decimal and long-list changes. The 100M workloads
use eight workers. The smaller phrase tests compare file and row-group scheduling.

HEADER
pairs "$d"/final-columns{DistinctGroups100,Phrases}.csv
echo
echo '## Long-list prefilter against v21 linear membership and DuckDB'
echo
triples "$d"/short-columns{Membership,Stress}.csv
echo
echo '## Page-local combining against v19 shared updates and DuckDB'
echo
triples "$d"/compare-columns{Skew,Phrases}.csv
echo
echo '## Compact initial range with sixteen probes against flat sets and DuckDB'
echo
triples "$d"/banks-columnsDistinct{,Groups,100}.csv
