# Two complete TPC-H queries on the worker pool

31 December 2026 · Reader at `1826513` · [Trials](lineitem.json.gz) · [Reference values](lineitem-answers.json) · [Original SQL and controls](../../analytics/qa_cases.py) · [Coverage](../../../ROADMAP.json)

ZeroDuck's opt-in `--analytics` reader matched **Q1 and Q6** on the
entire SF1 LINEITEM table. This is a development comparison of two of 22
queries. It carries no official TPC-H score. These are separate runs from
the [part-key index study](../tpch/README.md) and the [earlier sales and
CELLxGENE results](README.md).

| Statement | Result rows | ZeroDuck ms | DuckDB CLI ms | DuckDB ÷ ZeroDuck | Parquet MB | GETs including index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1, price summary | 4 | 879.61 | 1,055.56 | 1.20× | 53.81 | 100 |
| Q6, discount revenue | 1 | 820.35 | 978.32 | 1.19× | 48.55 | 196 |
| Different year and discount bounds | 1 | 836.19 | 1,038.36 | 1.24× | 48.55 | 196 |
| Conditional shipping totals | 7 | 1,169.02 | 1,371.91 | 1.17× | 69.30 | 292 |
| Leap-day equality | 1 | 830.59 | 980.32 | 1.18× | 48.55 | 198 |

The five medians sum to **4.536 s vs 5.424 s**. The ratio of sums is
1.196× and the geometric mean of five ratios is 1.197×. Every timed
answer matched. Q6 returned exactly **123141078.2283**. Q1 returned all
40 cells in order, including charges to six decimal places.

## What the timings tell us

1. **Data movement sets a floor.** One pass per engine fetched 268,755,586
   Parquet bytes plus 810,601 index bytes in 982 requests. At the test
   link's 64 MiB/s cap, transferring just that payload takes 4.017 s.
   Even an ideal implementation moving the same bytes could reach only
   about 1.35× against this measured DuckDB time. Across the six
   interfaces we saw 274.18 MB and 274.21 MB by summed median TX,
   including the payload, TLS, HTTP and worker exchange.
2. **A rare result can touch every group.** The single-day lookup used
   the secondary index. February 29, 1996 occurred in every group.
   The directory needed two more GETs and 5,651 extra bytes compared
   with Q6's inventory walk. Both fetched the same four columns in 192
   ranges. On this layout, adding a day index alone saves no scan work.
3. **Elapsed time and CPU can move in opposite directions.** Q1 used
   1,177 vs 964 ms of combined compute CPU. The ZeroDuck workers decode
   directly into the query while receiving data. The harness stages
   projected Parquet before starting DuckDB. The lower elapsed time
   cannot establish a CPU advantage on Q1. For Q6 the CPU figures were
   597 vs 921 ms. Comparisons include the per-task CLI cost.
4. **Writes stayed local.** Zero object writes for either engine.
   ZeroDuck emitted no spill runs. The CLI adapter staged 269.61 MB of
   logical temporary files per five-query pass. Its internal spill amount
   is unknown. Linux reported zero block writes during these intervals.
   Buffered writes can be flushed later or discarded.
5. **Memory was sampled separately.** At 5 ms intervals on Q1, peak
   combined memory was 192.4 MiB vs 305.8 MiB. Maximum sample ages
   were 25 and 33 ms. The sampler missed some handles in 4 of 801
   and 47 of 1,205 process samples, respectively. Short peaks can be missed.

## Additional validation

The [Linux regression](../../analytics/qa_values_guest.py) checks 281
complete answers, 12 expected errors, all eight fixed-width decimal
encodings, INT32 and INT64 coefficients, plus four dictionary-padding
cases. It includes new parameters and generated expressions, two monetary
scales, reverse order, negative prices, NULLs, leap-day bounds, and tiny
group budgets. Q1 forced spill on both workers and merger for both
small layouts. A separate test sent all 146,097 dates in a 400-year cycle
through the scanner and formatter. The [local instruction proofs](../../../verification/README.md#analytical-sql-on-pinned-columns)
cover specific operations. No proof spans the whole query.

## What a pass means

* DuckDB 2.0.1 generated eight physical shards of SF1 LINEITEM using
  DBGEN. Each uses Snappy, Parquet V1, groups up to 65,536 rows and four
  DECIMAL(15,2) input fields stored in INT64. The 96 groups cover
  6,001,215 rows in 207,667,045 Parquet bytes. The timed scans use all generated rows. Other TPC-H tables play no role in Q1 or Q6.
* Preparation checks the two SQL strings byte for byte against
  `tpch_queries()`. DuckDB runs those complete statements on the
  original Parquet, then compares column names, row order and values to
  `tpch_answers()`. The application takes those same SQL strings. Each
  timed answer and each resource profile is checked against the original
  file result. The three additional statements vary the date bounds,
  compare two columns inside CASE and exercise a single-date lookup.
  They add no TPC-H coverage.
* Exact decimal values stay decimal throughout the comparison. The
  original-file DOUBLE references use 1e-12 absolute and relative tolerance
  against the supplied answers. Individual averages from the pool must
  match the original-file results within 1e-14 relative or 1e-15 absolute
  error. The [offline audit](../../analytics/qa_report.py) verifies the
  ordered exact cells, NULLs and every average against the archived answers.
* ZeroDuck binds the statement, selects ranges and produces the worker
  assignments. The stock DuckDB CLI executes separately specified partial
  and final SQL inside that same harness. The comparison includes the
  shared binder, worker rebind, program starts, storage GETs, execution,
  transmission and final merge. Both engines also pay their own parsing
  and planning costs for the programs they execute. This measures the
  worker pool with a CLI control. In-process DuckDB, a native DuckDB plan
  over all eight files and managed cloud services are different comparisons.
* Each query has four readers and a coordinator, each limited to one
  Linux CPU and 256 MiB, with swap disabled. The admission budget is
  200 MiB of temporary disk in total, 40 MiB per active slot. Each
  container has a 340 MiB scratch volume. The common read-only HTTPS
  mirror has a 64 MiB/s shared link. Setup and container startup precede
  the timer. The study alternates engines, rotates statement order and
  uses four timed runs per engine per statement. Background load can
  affect any of these short series. All participants share one Mac.

## A problem the one-day query caught

The first fixture used DuckDB's default Parquet writer. The stock CLI
control stages only selected column chunks in a sparse local file. The
original footer still advertised Bloom filters elsewhere in the file.
DuckDB tried to read those bytes for date equality. The first two
range-filter runs succeeded before equality failed with
`TProtocolException: Invalid data`. The incomplete run was discarded.

On one shard the intact file returned **46671.6394**. The sparse copy
failed. Restoring only the 12 Bloom filters for the shipment date
(49,344 bytes) brought back that exact answer. The fault was in the
harness. The regenerated files use `WRITE_BLOOM_FILTER FALSE` for both
engines. Preparation also checks that there are no external Bloom or
page-index offsets. All five full-table references remained identical.
The separate ZeroDuck row-group directory is still present.

## Reproduction

The first command audits the archived numbers from the current checkout.
Run the remaining commands at commit `1826513` to reproduce the exact
reader timed here. A later reader has different instruction bytes and
needs its own receipt. See the [single-CPU comparison](local.md) for
the next build.

Run from the repository root. The [offline mirror lab](../../platforms/README.md#lightweight-local-comparisons-on-a-mac)
needs the normal workspace, Linux ARM64 binaries, and DuckDB 2.0.1 with
the matching TPCH extension already available at `.build/tpch.duckdb_extension`
or in DuckDB's local extension cache. Use a fresh working directory and
one private lab at a time. No R2 account or live deployment is involved.

```sh
python3 -B -S benchmarks/analytics/qa_report.py --lineitem --check-dashboard
bash engine/sql/analytics/build.sh
bash benchmarks/analytics/qualify.sh

(
  set -e
  source benchmarks/platforms/env.sh
  export PYTHONPATH="$PWD/benchmarks/analytics:$PYTHONPATH"
  study=benchmarks/analytics/qa_study.py
  work=$(mktemp -d .build/lineitem.XXXXXXXX)
  .venv/bin/python -B "$study" prepare --lineitem --fixture "$work/input"
  .venv/bin/python -B benchmarks/platforms/laboratory.py start --mirror-only
  trap '.venv/bin/python -B benchmarks/platforms/laboratory.py stop' EXIT
  .venv/bin/python -B "$study" run --fixture "$work/input" --reps 4 --output "$work/pairs.json.gz"
  python3 -B -S benchmarks/analytics/qa_report.py --lineitem "$work/pairs.json.gz"
)
```

The strict report checks this layout and build. Changing the writer,
shard count or SQL requires a new study and independent reference check.
Partial logs are useful for diagnosis and never enter the table.
