# Single-node benchmark

[Interactive three-engine comparison](https://kamikaz1k.github.io/zeroduck/benchmarks.html) ·
[Hosted Linux runbook](../hosted/README.md) ·
[New datasets and sparse joins](../results/holdout/README.md) ·
[Apple guest results and previous runs](../results/single_node/README.md) ·
[Open the local report](http://127.0.0.1:8798/movielens/plan#node) ·
[Earlier ZeroDuck sizes](../results/sizes/README.md)

This is a local comparison of the standalone [`bin/zeroduck`](../../engine/sql/native/README.md) ARM64 CLI,
[DuckDB 2.0.1](https://github.com/duckdb/duckdb/releases/tag/v2.0.1) and
[Iceblood 0.5.0](https://github.com/nicosuave/iceblood/releases/tag/v0.5.0).
It measures the same Parquet inputs with the same machine budget. Call
paths, supported SQL and output protocols differ. There is no object storage
traffic during the queries. No remote index, Python analytics adapter,
streaming reader or distributed runtime is included in the native image.

The primary runner calls `bin/zeroduck -q SQL [--dimension FILE] -- FILE...`
directly. Only the session lane needs `engine/repl.sh`. The archived
[spill comparison](../results/external/README.md) used the raw 85,056-byte
SQL core. `bash benchmarks/single_node/external.sh check` runs the direct SQL
matrix, pressure controls and untimed CLI checks. For offline replay,
run `python3 -B -S benchmarks/single_node/external_report.py`. The earlier
recordings below cover different readers and some include shell timing.
Keep those historical results separate.

The [partitioned comparison](../results/partitioned/README.md) measures
the current and first native CLIs alongside both reference engines in
the same Linux guest. Use `bash benchmarks/single_node/partitioned.sh`
with `check`, `plans` or `indexed` for correctness. The separate `archive`,
`startup` and `stress` runs require the full local inputs. The
[offline verifier](partitioned_report.py) checks result hashes, execution
order, trial counts and the per-engine CPU and memory settings before
reconstructing the chart.

The [adaptive comparison](../results/adaptive/README.md) records 36
archive queries, grouped counts and join controls on four CPUs. It also
separates cold launch from first answer on one CPU. The test readers force
ordinary probes, shared lookup or tiny capacities. Check the saved runs
with `python3 -B -S benchmarks/single_node/adaptive_report.py`.

The earlier [sparse join comparison](../results/sparse/README.md) replays the
original 18 joins and exercises 22 controls on four CPUs with the
sparse and text builds. `bash benchmarks/single_node/sparse.sh check`
also checks the public command, prompt, transformed IDs and key capacity.
The historical Apple and hosted recordings used `zeroduck-text`. The
preregistered controls retain that image for exact replay.

The [Iceblood review](ICEBLOOD.md) ranks optimization opportunities.
The [adversarial review](GENERALIZATION.md) examines how much the results
depend on workload selection and input layouts. It caught a gap in the
archive verifier. Replay now reconstructs the SQL digest and every ordered
file list including the join dimension for all 51 entries. All archived
entries passed. Swapped dimensions, bogus SQL and reordered paths fail
the new [mutation tests](test_single_node.py).

The method below describes the eight-CPU Apple guest. The manual cloud
run uses four CPUs and checks four consecutive requests in each session.
Its results form a separate series. Both use native Linux ARM64.

## What the clocks measure

The longer session and startup study below has a separate schedule from
[the spill trials](../results/external/README.md). Current local runs score
3,294 native and session answers. The original recording included 1,296
additional timings from a four-way comparison with the shell.

| Question | Start | Stop | Repetitions per engine |
|---|---|---|---:|
| Cold startup | Just before Linux fork | First observed open of the input Parquet file | 72 |
| Cold first answer | Same clock | Process exit after output | Same 72 |
| Cached executable, new process | Both milestones above with resident input and executable pages | First open and exit | 72 |
| Local SQL | Before fork with the normal file cache | Process exit after CSV | 12 on eight CPUs, 6 on one CPU |
| Existing session | Before writing the second SQL request | Last expected CSV row or final Arrow status | 6 on eight CPUs |
| Historical shell path handling only | Before fork with absolute paths for every engine | Process exit after CSV | 8 on eight CPUs |
| Additional queries | Before fork with the normal file cache | Process exit after CSV | 6 on eight CPUs |

**Cold** is scoped to Linux file pages. Each engine runs from a private
copy in the guest. [The collector](collect.py) flushes and requests eviction
of only those files using `POSIX_FADV_DONTNEED`. It verifies the actual page
counts with `mincore` before every launch. The cold condition requires zero
resident pages. The cached control requires all pages resident. Both include
the executable and [five-row file](../../examples/orders.parquet). The older
`./zeroduck` recordings included all three script files too. There is no global cache
drop, VM boot, cold host disk guarantee or shared-library eviction. An
initial pilot left some Iceblood pages resident and was discarded before
scoring. The collector retries until the requested state is verified, or
fails the run.

[The native timer](measure.c) uses `CLOCK_MONOTONIC_RAW` from before
`fork` to `wait4`, with the output and error files already created.
For startup, the observer is on CPU 7 and the child on CPU 0. An
`inotify` watch reports the first `IN_OPEN` on the input. This includes
scheduling, exec, CLI settings, early SQL work and notification delay.
It measures time until the engine starts accessing data. It cannot isolate
the dynamic linker, exclude all query parsing or prove readiness for every
SQL query. The exit clock includes teardown. The two milestones are paired
observations of the same command. Both use this SQL and require `3,100`.

```sql
SELECT count(*), sum(amount) FROM t WHERE customer_id >= 1000;
```

**Existing session** sends the SQL twice on a new connection per round.
Only the second response contributes to the chart. Caches may be reused,
including any repeated-query optimizations. The host checks both answers.
The ZeroDuck prompt binds paths once and launches the native reader per
statement. DuckDB uses a resident CLI and CSV. Iceblood uses its
[pipe protocol](https://github.com/nicosuave/iceblood/blob/v0.5.0/docs/pipe.md)
with Arrow IPC. The [client](resident.py) includes local transport, reads
through the last result row or final status, then checks for unexpected
trailing output at close. The [decoder](decode.py) verifies every distinct
Arrow stream and checks the warm-up and measured responses by column
position. Conversion and digest checking are outside the measured interval.
Session timings include client overhead and differ from an in-process library
benchmark. Never subtract one suite median from another to infer pure
execution time.

## Data, answers and limits

- [18 original statements](../results/sql/archive.tsv) cover New York taxi
  data, TPC-H projections, original ClickBench shards and narrow projections.
  [18 joins](../sql/joins/cases.tsv) include taxi, ClickBench, TPC-H SF1 and
  SF10 projections and synthetic dimension layouts. [14 additional scans](../sql/other.tsv)
  exercise eight original ClickBench files, numbered 92 through 99. The
  three suites stay separate. They do not represent a full standard benchmark.
- [Case definitions](cases.py) keep the original SQL and expected answer
  hashes. For joins, ZeroDuck receives relations t and d as command-line
  paths. DuckDB and Iceblood see the same paths inside `read_parquet`
  with aliases preserved. The historical shell control expanded each input to an absolute
  path for every engine and included the ordinary file-by-file checks in
  `./zeroduck`. Direct native SQL bypasses those shell checks.
- Reference answers come from the existing [scan](../sql/cases.tsv),
  [join](../sql/joins/answers.txt) and additional query fixtures.
  For rankings with unspecified tie order, we check descending counts
  before sorting the complete rows for comparison. A changed member of a
  top ten fails, even at equal counts. Integers, exact fractions, explicit
  NULLs and encoded text are compared without a floating-point tolerance.
- The engines run one at a time on the same Linux ARM64 guest. Affinity
  constrains every child to CPU 0 or CPUs 0–7. The whole guest has a
  5 GiB cgroup cap and eight CPUs. DuckDB gets `SET threads`, a 3 GiB
  engine memory setting and a 2 GiB temporary space setting. Iceblood gets
  `--workers` and `--memory 3072`. ZeroDuck chooses its own workers
  inside that affinity mask and uses its existing buffers. Engine-specific
  allocators and spill policies are different. This is not an equal-RSS
  or disk-cap test. Scratch and result files stay on local Linux disk.
- Every trial checks the answers. Before timing we run an untimed
  verification per engine and query. Engine order uses all permutations,
  shuffled with a fixed seed. The historical four-way control used two balanced
  Latin squares. Cold and cached order alternate. The query order is fixed.
  Repeating a query can warm the page cache, which is left alone outside
  the startup test. The data is larger than guest RAM.
- Totals sum each query's median in that configuration. They give expensive
  statements more influence than cheap ones. A win is a strictly lowest
  per-query median. No confidence claim follows from a narrow win. The
  p95 is the nearest-rank percentile over the 72 launches of one kind.
  `wait4` reports Linux CPU usage including waited-for children and a
  process high-water RSS, which can understate combined worker memory.
  The executable segment size includes embedded data and padding. Stripped
  and compressed copies are for size comparison only.
- Individual run records contain SHA-256 identities for images and inputs,
  physical file lengths, normalized SQL fingerprints, timings, CPU usage,
  page residency, answer hashes and the small IPC replies. The [audit](audit.py)
  rejects partial runs, wrong hashes, duplicate timings, changes in policy,
  overlapping measurement windows and unbalanced rotations.

## Reproduce or add a point

Replay the checked-in evidence on the host with the project's Python
environment and PyArrow. This works offline, without a VM or large dataset.

```sh
.venv/bin/python -B workspace/check.py single-node
.venv/bin/python -B benchmarks/single_node/report.py --check
```

For new measurements use the existing [Apple guest](../vm/README.md),
with its original local files, [holdout inputs](../vm/holdout.sh),
pinned DuckDB CLI, `/scripts` and `/inputs` mounts and the project
[guest Python runtime](../scatter/README.md). Run `bash examples/setup.sh --native`
for the packer. The runner rebuilds `bin/zeroduck` and verifies the
release pins. Prepare the [join inputs](../sql/joins/fixtures.py)
including the scale and TPC-H files. The first invocation downloads the
pinned Iceblood release archive if absent. The archive and release
executables are checksum checked. No CLI is redistributed here.

```sh
bash benchmarks/single_node/run.sh --smoke
bash benchmarks/single_node/run.sh
```

Use an otherwise idle machine. The driver stages private copies, runs
one guest command and cleans just its own temporary directories. Keep at
least a few GiB free for the fixture copies and transient output. The smoke
path checks all input fingerprints and every transport with a short sample.
Only a complete run can append to [the history](../results/single_node/history.json).
The runner retains raw outputs locally under `.build/single-node/`. To
resume reporting after a host-side issue, use
`.venv/bin/python -B benchmarks/single_node/report.py --record DIR` on
that complete directory. Existing timestamps cannot be overwritten.
`--refresh` regenerates the tables from the original recordings.

Use a new series for a different workload or protocol. An engine upgrade
requires reviewing the CLI hash in [audit.py](audit.py) and the matching
archive pin in [run.sh](run.sh). Run the three engines together again.
Do not carry timings from a previous build into the new row.
