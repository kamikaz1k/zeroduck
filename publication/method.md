# Reproducing the ZeroDuck measurements

This page covers the original positional reader. For the comparison that
includes parsing and planning on both sides, use the [SQL benchmark
instructions](../benchmarks/sql/README.md) and [SQL timings](../benchmarks/results/sql/README.md).

[Article](README.md) · [Post drafts and image descriptions](thread.md) · [All queries](queries.csv) · [Detailed research log](../benchmarks/results/goal/README.md)

## Check the arithmetic

Run the following from the repository root using Python 3.10 or newer.
All three commands use the standard library. Keep Python assertions enabled.

```sh
python3 publication/recalculate.py
python3 publication/audit.py
python3 publication/evidence.py
```

1. [recalculate.py](recalculate.py) needs only [pairs.csv](pairs.csv),
   [passes.csv](passes.csv), [queries.csv](queries.csv) and [metrics.json](metrics.json).
   In the standalone media bundle, run `python3 recalculate.py` in the
   directory with those four files. This checks the arithmetic, including
   the result of omitting each query in turn.
2. [audit.py](audit.py) rebuilds those files from the archived measurements
   and fails if they differ. It checks binary identities, driver versions,
   query and engine order, warmups, recorded resource counters, result
   signatures and study manifests. Use `--write` only to regenerate exports.
3. [evidence.py](evidence.py) matches the archived proof receipts to the
   actual instruction bytes, compares harness and specification digests,
   and checks the study counts behind the examples. This checks consistency
   of a record. [Running the solvers](../verification/README.md#run-from-the-project-root)
   separately tests the propositions again.

## What the ratios mean

For a timed pair let `D` be DuckDB microseconds and `Z` ZeroDuck
microseconds. All speedups use DuckDB time in the numerator. Values over
one favor ZeroDuck. Every timed pair has equal weight within its query.

| Statistic | Calculation | Question |
| --- | --- | --- |
| Per-query speedup | Median of `D / Z` over 48 pairs | How large was the typical relative win in a matched round? |
| Geometric mean | Exponential of the mean log of the 18 per-query speedups | How large was the typical factor with equal weight per query? |
| Summed medians | Sum of 18 DuckDB medians divided by sum of 18 ZeroDuck medians | What if each query cost its own median time and ran once? |
| Time saved | Median `D` minus median `Z` for each query | Where did the wall-clock difference come from? |
| Complete-pass speedup | Sum of `D` divided by sum of `Z` within one list round, then median across rounds | How did actual runs of the entire list compare? |

Dividing displayed per-query times can give a different answer from
the paired median. For example, Q8 has 31.56 ms and 3.44 ms as independent
medians. Their ratio is 9.17×. Taking the paired ratios first gives
**8.97×**, the value plotted. The 6.404 and 3.005 seconds on the first
chart are totals of medians. The separate back-to-back experiment is the
one that timed actual lists.

## Individually repeated queries

The [three campaigns](../benchmarks/results/goal/v47-pooled.md) used
the same v47 executable and the same DuckDB 2.0.1 CLI. For each campaign,
the harness visits the 18 cases in forward and reverse order. Each case
gets a reference answer, a warmup per engine and eight timed pairs in
each direction. Three campaigns × two directions × eight pairs gives
48 pairs per query and 864 pairs overall. All measured rounds count,
including high-load periods. The first 14 cases were fixed before the
optimization effort. The four additional grouped reports formed the
expanded panel. These queries informed development.

| Campaign | Summed medians | Geometric mean | DuckDB first, summed | ZeroDuck first, summed |
| --- | ---: | ---: | ---: | ---: |
| [1](../benchmarks/results/goal/v47-expanded.md) | 2.179× | 2.753× | 1.888× | 2.365× |
| [2](../benchmarks/results/goal/v47-repeat-expanded.md) | 2.035× | 2.674× | 1.736× | 2.465× |
| [3](../benchmarks/results/goal/v47-third-expanded.md) | 2.227× | 2.720× | 1.943× | 2.445× |
| **Pooled raw pairs** | **2.131×** | **2.703×** | **1.857×** | **2.324×** |

The engine-order split is a post hoc sensitivity check. Round zero
warms ZeroDuck then DuckDB. The next pairs go DuckDB then ZeroDuck,
ZeroDuck then DuckDB, and so on. That means the first engine always
repeats the preceding engine. Run order, cache state and other host
activity cannot be separated by this split. A future experiment could
vary the prior engine independently of the current order.

Two other sensitivity checks use the same measurements. Keeping only
the 12 queries on the original ClickBench files gives 2.109× summed and
2.600× geometric. Omitting the largest contributor, Q21, gives 1.852×
summed. Neither subset replaces the 18-query panel. Repetition on this
one machine cannot establish how the ratios will transfer to other hosts.

## What was timed and checked

- The shared Apple Silicon Mac ran an eight-vCPU, 5 GiB persistent Linux
  ARM64 guest. Both engines read the same guest-local Parquet files. No
  download, container startup, generated benchmark data or DuckDB native
  database import is in the timed interval. No result cache is used.
- Each ZeroDuck call starts a fresh process. The DuckDB CLI remains open
  with eight threads. SQL parsing and planning on DuckDB, argument parsing
  on ZeroDuck, file access, computation and result output are included.
  The [monotonic timer](../benchmarks/monotonic.hex) charges both paths
  its communication overhead. File caches may remain warm. No attempt
  was made to subtract timing overhead or to correct for host load.
- The [frozen driver](../benchmarks/results/goal/v47-drivers/benchmarks/vm/scan_trials.sh)
  compares outputs after each query. The [workloads](../benchmarks/results/goal/v47-drivers/benchmarks/vm/scan_cases.sh)
  and [ranking cases](../benchmarks/results/goal/v47-drivers/benchmarks/runtime_cases.sh)
  give the exact SQL and ZeroDuck arguments. Q9, Q11, Q14 and Q15 must
  return all ten expected rows in descending count order. The comparison
  allows ties in a different order and rejects a change in membership.
- The [back-to-back studies](../benchmarks/results/goal/distance48.md)
  ran three engines in balanced orders. Only the installed v47 and
  DuckDB contribute to the 168 and 204 paired totals. No experimental
  third reader contributes a second observation, even if byte-identical.
  The [other 14](../benchmarks/results/goal/alternate-control47.md) use
  shards 92–99 with 7,997,497 rows. The quartiles use inclusive linear
  interpolation. These studies differ in timing, file access history and
  scheduling from the repeated pairs. They cannot isolate a single cause.

## Repeat the answer checks

The [untimed replay](replay.py) requires Python 3.11 or newer, the
[pinned packages](../tests/requirements.txt) and the original 140 local
inputs under `.build/real`. The [guest manifest](../benchmarks/results/vm/files.sha256)
and [projection manifest](../benchmarks/results/arm-scan/apple-holdout.sha256)
pin the expected bytes. The GitHub demo files are separate.

```sh
.venv/bin/python publication/replay.py > .build/answer-replay.json
cmp .build/answer-replay.json publication/replay.json
```

The script checks file SHA-256 values before executing independently
expressed SQL. The saved run used DuckDB 2.0.1 on macOS with filter pushdown
and page indexes disabled. This configuration applies only to this
correctness check. PyArrow 26.0.1 separately counted IDs and literal URL
matches with page checksums enabled where present. See the [recorded
totals](replay.json). Byte counts are column metadata and value lengths.
Physical I/O, decompressed page size and process memory are different
measurements. For the separate inconsistent-index fixtures see
[DUCKDB-001](../BUGS.md).

For new timings, follow [guest setup and release commands](../benchmarks/vm/README.md#direct-analytical-benchmark).
Use a fresh evidence directory and keep the installed reader fixed.
The privately hosted sample blobs provide a small functional demo and
cannot reproduce the benchmark timings.

## Render the shareable material

The repository includes the figures already. To rebuild them, install
Pillow 13 and run `python3 publication/figures.py`. The saved run used
Avenir Next, Helvetica Neue and Menlo on macOS. Other systems can use
DejaVu Sans and DejaVu Sans Mono. Font metrics can vary.

Install Python-Markdown 3.8.2 and run `python3 publication/export.py`
to create the self-contained article and media ZIP in `output/`. This
step runs locally. The export leaves repository-only links as text and
includes no raw URL values or private repository address.
