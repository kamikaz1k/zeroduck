# From SQL text to checked Parquet answers

See the [results](../results/sql/README.md) and
[SQL reference](../../engine/sql/README.md). Everything here is test
equipment. ZeroDuck executes SQL entirely inside the packed Linux ARM64
image. The scripts do not tokenize SQL, select physical operations for
the SQL reader or supply it with query identifiers.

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
.venv/bin/python benchmarks/sizes.py
.venv/bin/python benchmarks/sql/check_counts.py
bash tests/sql/layout.sh
.venv/bin/python tests/sql/check_queries.py
.venv/bin/python tests/check_repl.py
```

For the [capability table](../../engine/sql/CAPABILITIES.md), pack the
prior v47 reader too. Run `.tools/zero pack --file engine/table.hex --out .build/v47 --executable`,
then `.venv/bin/python tests/sql/check_capabilities.py`. The 38 probes
compare v47 and the SQL reader with DuckDB on the bundled data. The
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
