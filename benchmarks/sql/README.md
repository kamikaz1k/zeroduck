# From SQL text to checked Parquet answers

See the [text and Zstandard results](../results/analytics/strings.md) and
[SQL reference](../../engine/sql/README.md). Everything here is test
equipment. ZeroDuck executes SQL entirely inside the packed Linux ARM64
image. The scripts do not tokenize SQL, select physical operations for
the SQL reader or supply it with query identifiers.

The [first 18-query run](../results/sql/README.md) uses the frozen
single-table reader. The [join study](../results/sql-joins/README.md)
measured the bounded reader. Its exact image is still available with
`ZERODUCK_SQL_READER=baseline`. The [buffered study](../results/sql-promotion/README.md)
uses `ZERODUCK_SQL_READER=buffered`. The [shared reader](../results/sql-compact/README.md)
is the earlier default. It has two-engine measurements for both single-table
panels and the 18 joins, plus matched trials with the buffered reader.
The `text` build has a [separate comparison](../results/analytics/strings.md)
on original files and matched pages compressed with Snappy or Zstandard.
The earlier `sparse` reader uses the same single-table code and changes
[how workers probe and aggregate joins](../results/sparse/README.md).
The default [adaptive reader](../../engine/sql/adaptive/README.md)
adds external grouped counts and bounded join attempts. Reproduce the
[comparison with DuckDB and Iceblood](../results/adaptive/README.md)
separately from the historical runs below.
Set `ZERODUCK_SQL_READER=text` or `ZERODUCK_SQL_READER=shared` to replay
the CLI checks on either older build.

## Check the saved experiment offline

Run commands from the repository root with the [Python environment](../../README.md#recreate-the-local-tools).
The first two commands work with a Git archive alone and Python 3.10+
using its standard library. They check the SQL timing evidence and
the corresponding dashboard data and capability table. The broader
historical dashboard audit needs [the recorded positional binaries](../results/goal/README.md)
in `.build/runtime-bin`. Opening the HTML requires no additional files.

```sh
.venv/bin/python benchmarks/sql/report.py --check
.venv/bin/python tests/sql/check_report.py
.venv/bin/python benchmarks/sql/joins/study.py
.venv/bin/python benchmarks/sql/joins/promotion.py
.venv/bin/python benchmarks/sql/joins/compact.py
.venv/bin/python benchmarks/sizes.py
.venv/bin/python benchmarks/sql/check_counts.py
bash tests/sql/layout.sh
.venv/bin/python tests/sql/check_queries.py
.venv/bin/python tests/sql/check_queries.py --reader .build/zeroduck-shared
.venv/bin/python tests/sql/check_joins.py
.venv/bin/python tests/sql/check_join_codec.py --reader .build/zeroduck-shared
.venv/bin/python tests/sql/check_queries.py --reader .build/zeroduck-text
.venv/bin/python tests/sql/check_joins.py --reader .build/zeroduck-text
.venv/bin/python tests/sql/check_join_codec.py --reader .build/zeroduck-text
.venv/bin/python tests/sql/check_capabilities.py --reader text
.venv/bin/python -B workspace/check.py sparse-hash sparse join-transforms single-node
.venv/bin/python tests/check_repl.py
```

For the [capability table](../../engine/sql/CAPABILITIES.md), pack the
prior v47 reader too. Run `.tools/zero pack --file engine/table.hex --out .build/v47 --executable`,
then `.venv/bin/python tests/sql/check_capabilities.py`. The 40 probes
compare v47 and both SQL readers with DuckDB on the bundled data. The
saved answers and support table were checked in Docker and the Apple VM.

The [packed size history](../results/sizes/README.md) and [count
diagnostics](../results/verification/aggregate/README.md) have separate
audits. The supplemental timing runs never enter the release score.

The differential test generates its own nullable shards with PyArrow.
On an ARM64 Linux machine it can run the reader directly. On macOS the
default is Docker. Use `--apple` with the named guest below, and `--seed N`
to change predicate combinations. The tests include identifiers with
quotes, reordered columns, signed endpoints, CSV escaping, NULL groups,
out-of-order file lists, composite groups and errors. The proof and
emulation commands are [separate](../../verification/README.md#sql-frontend-and-workers).

## Repeat the SQL joins

The [profiling guide](joins/profile/README.md) uses these inputs to
measure the experimental schedulers, decoder and grouped output.
The [worker comparison](joins/balance/README.md) repeats the same SQL
with CPU accounting, different worker counts and two clients. Its
[results](../results/sql-join-balance/README.md) separate CPU work,
parallelism and elapsed time.

Use the same Apple guest and 140 original input files as the timed
workload below. The [fixture builder](joins/fixtures.py) adds 60 Parquet
files, all copied into the guest before measurement. The scripts use
DuckDB 2.0.1 with its signed TPC-H extension for input generation and
reference answers. Keep the generated files in `.build`. The benchmark
uses the original paths only for the taxi, ClickBench and lineitem
projections.

```sh
bash tests/sql/layout.sh --stages
.venv/bin/python tests/join_scale.py
# If the extension is absent from both DuckDB and .build
.venv/bin/python -c 'import duckdb; duckdb.execute("INSTALL tpch")'
.venv/bin/python benchmarks/sql/joins/tpch.py
.venv/bin/python benchmarks/sql/joins/holdout.py | diff - benchmarks/sql/joins/holdout-answers.txt
bash benchmarks/sql/check_cli.sh --joins
bash benchmarks/sql/joins/run.sh
bash benchmarks/sql/joins/control.sh --compact
SQL_READER=.build/zeroduck-shared HASH_READER=.build/zeroduck-joins bash benchmarks/sql/joins/run.sh
SQL_READER=.build/zeroduck-shared HASH_READER=.build/zeroduck-joins DECODER_READER=.build/zeroduck-decoder bash benchmarks/sql/joins/run.sh
```

The compact control runs the 18 and 14 single-table panels in all six
orders with DuckDB and Buffered. It then runs direct pairs and full lists.
Use `--compact-control` and `--compact-direct` to separate those phases.
The last command above compares three ZeroDuck layouts and DuckDB in
12 orders balancing both seats and immediate predecessors. See the
[compact study](../results/sql-compact/README.md) for the identical-image
control and additional joins.

To reproduce the earlier buffered promotion and its launch-name test, run

```sh
bash benchmarks/sql/joins/control.sh --promote
bash benchmarks/sql/joins/check_isolation.sh
```

These two commands must run in order. The first stages both SQL
executables by digest, checks 140 inputs and measures 18 primary and
14 other statements in both directions. It tests every order of the two
readers and DuckDB, then times direct pairs and complete lists.
Omit `--promote` to reproduce the older bounded vs. single-table study.

The isolation check first runs a real join against a diagnostic with
all 24 changed instructions replaced by error exits. It then runs each
single-table answer through the diagnostic and checks both binaries
under both launch names. Its timings stay outside the DuckDB score.
Run `python3 -B benchmarks/sql/joins/promotion.py` to audit the saved
controls without a guest, or pass a fresh controls directory and a fresh
isolation directory to the two shell commands for new measurements.
For a direct join comparison with the previous CLI, use
`HASH_READER=.build/zeroduck-joins bash benchmarks/sql/joins/run.sh`.

Each run prints a new output directory. Run one timing campaign at a time.
`run.sh` takes an output directory, a round count and a suite. Use
`cases` for the 18 joins, `placements` for the 18 equivalent filter
placements, and `holdout` for the 12 sensitivity checks. The optional
`SQL_READER` selects a candidate. `HASH_READER` adds a comparison
executable in all six permutations with DuckDB. For example, to repeat
the comparison of group lookup against per-key reduction, run

```sh
SQL_READER=.build/join-attribute HASH_READER=.build/join-reduce \
  bash benchmarks/sql/joins/run.sh "$(mktemp -d .build/grouping.XXXXXXXX)" 12 cases
```

To see how a gap in the selected dimension keys changes performance,
compare both builds on the same inputs with and without one key. This
also checks large result sets by grouping on the entire supplier key.

```sh
SQL_READER=.build/join-bounded HASH_READER=.build/join-attribute \
  bash benchmarks/sql/joins/run.sh "$(mktemp -d .build/gaps.XXXXXXXX)" 6 holdout
```

The [study](joins/study.py) verifies the saved comparisons and controls
offline. The [join report](../results/sql-joins/README.md) explains the
inputs, baselines, size, verification and limits. The 18 join queries
are separate from the single-table campaign.

## Repeat the timed workload

The original environment is the [persistent Apple Linux guest](../vm/README.md)
on eight vCPUs with a 5 GiB memory setting. It needs the original 100
ClickBench shards, 12 NYC taxi projections and the three directories of
28 additional projections. The guest has no network access and uses
Linux-local files. The host script records macOS load and system paging.
It will fail if the expected dataset, tagged image, CLI, timer, file
order or result hashes differ.

```sh
bash tests/layout.sh
mkdir -p .build/runtime-bin
cp .build/v47 .build/monotonic .build/runtime-bin/
run=$(mktemp -d .build/measure-sql.XXXXXXXX)

# Only if /tmp/holdout must be restaged from the existing host data
# bash benchmarks/vm/holdout.sh apple "$run"

benchmarks/vm/guests.sh apple bash /scripts/sql/check_inputs.sh > "$run/inputs.log"
bash benchmarks/sql/check_cli.sh
bash benchmarks/sql/run.sh main "$run"
.venv/bin/python benchmarks/sql/report.py --run "$run"
```

The report goes to `$run/summary.json`. `run.sh` prints the directory
and refuses to reuse a previous run. Do one experiment at a time.
The original timings remain intact. Repacking a different SQL image
requires a new digest, fresh proof records and a separate comparison.

The host also supports the following modes in new output directories.

| Mode | What is timed |
|---|---|
| `main` | Three paired campaigns and one complete-list comparison using the [original SQL](../results/sql/archive.tsv) with all paths |
| `cross` | SQL reader, DuckDB and positional v47 in all six orders |
| `compare` | The same three engines in all six orders for both individual queries and complete lists |
| `change` | SQL candidate, DuckDB and first SQL build in all six orders. Requires `.build/runtime-bin/sql-proof` packed from commit `b46acd6` |
| `bound` | Both engines receive the [short statements](cases.tsv) over `t`. DuckDB creates its temporary view before the timed calls |
| `paths` | Both engines receive the same short statements with `t` replaced by a literal `read_parquet` path list |
| `other` | The [other 14 queries](other.tsv) on ClickBench shards 92–99 with their own paired and full-list tests |

`check_cli.sh` separately checks all 18 statements through both
`./zeroduck -q` and the prompt. It runs each with `FROM t` and with
`read_parquet`. The launcher resolves relative taxi paths to absolute
ones, so the test makes the same adjustment inside those SQL literals.
It compares the results on the actual shards with the saved digests.
The shell launcher is outside the timing
boundary in all experiments. `report.py --run` is for a fresh `main` run.
`report.py --check` checks the saved studies without modifying them.
`report.py --rebuild` rewrites the tracked summaries from the full
published set of raw runs.

## Timing contract

1. [The driver](bench.sh) obtains the original file order and SQL from
   the [frozen query definitions](../vm/scan_cases.sh). The archive has
   one tab-separated line per query with label, SQL and file arguments.
   All statements are single-line SQL. SQL text and expected answer hashes
   are logged before a query contributes to the final report.
2. DuckDB 2.0.1 runs in a resident CLI with eight threads. Each repeated
   query block has its own session. Complete lists use one session per
   direction. ZeroDuck starts a fresh process for each statement. Its
   executable and timer are copied once per run, outside the clock. No
   prepared statements, cached results or precomputed physical plans.
3. The same persistent [monotonic timer](../vm/clock.sh) surrounds each
   request. Elapsed time includes SQL transport, parsing, binding,
   planning, execution and CSV output. For DuckDB the driver waits for a
   completion marker on the same connection. For ZeroDuck it waits for
   process exit. VM startup, packing, file staging, the host launcher,
   answer checking and the benchmark driver's list construction are
   outside the clock. The SQL list itself is parsed on each call.
4. Each block has a warmup for each engine, recorded as round zero and
   omitted from statistics. Timed rounds alternate DuckDB first and
   ZeroDuck first. Forward and reverse change query order. In this
   two-engine schedule the first engine repeats the preceding call at
   each round boundary. Splits by order are therefore also sensitive to
   the previous engine. Three-engine controls rotate all six permutations.
   With the last warmup as the first predecessor, each engine immediately
   follows each other engine exactly three times in the six timed rounds.
   For complete lists, the predecessor is the previous engine's list.
5. Every answer including warmups is checked. The driver empties the
   output file first. For the four original ranked reports it requires
   exactly ten descending counts and canonicalizes the rows to permit
   unspecified tie order. A different set of winning keys still fails.
   Other answers must match byte for byte. The separate 14-query control
   uses the [previously checked ranks and complete groups](../vm/alternate_check.sh).
6. [The audit](report.py) checks the identities, schedules, SQL digests,
   complete answers and host traces. It rejects missing, additional or
   reordered records. Pairs use the median of the matched ratios for
   each query. The geometric mean weights these 18 medians equally.
   The summed score divides the sum of DuckDB's 18 median times by
   the corresponding ZeroDuck sum. The raw score divides the two sums
   of **all** timed calls. Complete lists first sum the 18 measured
   calls per engine per pass, then take the median of the pass ratios.
   No observation is discarded for host pressure.

The 14-query control reuses the earlier question and result set. It uses
`octet_length(k)>0` in place of an explicit empty BLOB cast, the CLI's NULL
rendering for the integer key and `decode` for the text searches. It is
separate from the primary 18 and uses overlapping ClickBench data.
