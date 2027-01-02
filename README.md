# ZeroDuck

ZeroDuck is an experimental Linux ARM64 reader for analytical queries on
trusted Parquet files. The query path is hand-authored machine code in
[ZeroLang](https://github.com/vercel-labs/zerolang). It supports a subset
of filtered aggregates, grouping, exact distinct counts, ranking and
integer inner joins.
ZeroDuck is an independent [MIT-licensed](LICENSE) research project
with no affiliation to DuckDB.

[Try SQL](#try-sql-in-a-minute) · [Compare benchmarks](https://kamikaz1k.github.io/zeroduck/benchmarks.html) · [Read a long file list](#stream-a-file-list) · [Query a secondary index](#secondary-indexes-for-parquet) · [Workspace, checks & limits](workspace/README.md)

**How do you rank 200,000 parts with room for 4,096 counts?** ZeroDuck
saves partial counts on disk and combines them before choosing the top ten.
On TPC-H SF1, the winning part appeared 57 times across 32 files. It never
made any file’s top ten. [Follow those 57 rows through the reader](https://kamikaz1k.github.io/zeroduck/streaming.html).

| Use case | Reader | What we checked |
|---|---|---|
| Local SQL | [`bin/zeroduck`](engine/sql/native/README.md) · 88,472 bytes | [Single-node speed, size and cold starts](#single-node-comparison) and [Zstandard and text measurements](benchmarks/results/analytics/strings.md) |
| Long file lists or too many groups for memory | [`--files-from`](#stream-a-file-list) · 60,864 bytes | All 196,612 counts across 65,537 different files. All 1.5 million order counts in a separate SF1 test. |
| Skip remote data for an integer lookup | [Experimental secondary index](https://kamikaz1k.github.io/zeroduck/secondary-index.html) | 98.2% fewer Parquet bytes for [one selective R2 query](benchmarks/results/census/README.md#when-the-index-is-late). Common values can still touch most files. |
| Stream a pinned index into a remote aggregate | [`--r2-pin` research adapter](#stream-a-pinned-r2-snapshot) | 97.2% fewer bytes including the index for one grouped read on R2. The query driver held at 33.4 MiB in a separate [petabyte file-count model](benchmarks/results/remote_stream/README.md). |
| Split indexed reads across workers | [`--worker-pool`](#query-an-index-through-a-worker-pool) | [2,702 runtime and scheduling answers](benchmarks/results/platforms/README.md) plus [896 disk budget comparisons](benchmarks/results/platforms/README.md#what-survives-a-restart) on local Lambda emulators and EKS Distro pods. Zero object writes during queries. |
| Share the merge across four existing workers | [`--reducers` and `--distributed-sql`](engine/sql/exchange/README.md) | [One vs. four mergers](benchmarks/results/platforms/reducers.md) and [joins, sorting and exact distinct counts](benchmarks/results/platforms/relations.md) on indexed, pinned inputs. |

[SQL capabilities vs. DuckDB](engine/sql/CAPABILITIES.md) · [SQL reference](engine/sql/README.md) · [SQL benchmark](benchmarks/results/sql-compact/README.md) · [Why ZeroDuck was faster](publication/README.md) · [Performance dashboard](PROGRESS.html) · [Interactive roadmap](benchmarks/movielens/README.md#review-gaps-and-next-steps) · [Experiment log](PLAN.md) · [Verification](verification/README.md)

**Run local SQL directly on Linux ARM64.** Build once with
`bash examples/setup.sh --native`. Copy just `bin/zeroduck` to a Linux
ARM64 machine and supply the Parquet files. The executable needs no
shell, packer, Python or container at query time. The repository command
`./zeroduck` adds a prompt, sample downloads, Docker on other hosts and
access to the separate streaming and distributed readers.

**The local SQL reader spills exact distinct counts.**
A file can share keys with other files, so it would be wrong to add up
their separate counts. The [native reader](engine/sql/native/README.md)
keeps each partition’s first integer keys or grouped pairs in memory and
writes overflow blocks to one private local file. Workers finish different
partitions in parallel. Skew or exhausted buffers can still require a
[sorted replay](engine/sql/external/README.md), which also supports
byte-key and composite frequencies. Small queries keep their in-memory
paths. Query scratch never goes to object storage.
[Inspect the matched results](benchmarks/results/partitioned/README.md),
[try an integer join](#join-two-parquet-tables) or [compare builds](#which-reader-to-use).

```sh
# Force multiple runs on the five orders. Both regions appear more than once.
bin/zeroduck --scratch-mib 64 --spill-rows 2 --max-replays 0 \
  -q 'SELECT count(DISTINCT region) FROM t' examples/orders.parquet
# 2
```

Automatic mode allows 256 MiB of local scratch. For larger queries
raise `--scratch-mib` explicitly. Keep the same immutable files for the
entire query. Use `--max-replays 0` to prohibit a second scan or
`--scratch-mib 0` to prohibit spill. Check the exit status before using
streamed output.

The previous `text` reader improved string handling. On two million ClickBench rows
with the same pages before compression, a Zstandard URL filter took
**347 ms** vs 408 ms in the previous reader and 384 ms in DuckDB.
Snappy took 225, 226 and 475 ms respectively. The [one-CPU study](benchmarks/results/analytics/strings.md)
includes controls where the new build was slower, original files and
separate results for the indexed SQL path.

### Single-node comparison

The [partitioned comparison](benchmarks/results/partitioned/README.md)
uses `bin/zeroduck`, the previous native CLI, DuckDB and Iceblood on the
same local Parquet files. Each timed run checks the complete answer.

| Linux ARM64 · median ms | Prior native | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 36 original queries · sum of medians | 5,142.22 | 5,444.38 | 14,846.45 | 6,859.41 |
| 68M distinct · ordered | 10,477.80 | 676.19 | 1,142.60 | 451.38 |
| 68M distinct · permuted | 10,018.04 | 543.25 | 1,154.57 | 355.36 |
| 34.6M pairs · 8,000 groups | 9,051.58 | 502.69 | 680.76 | 446.50 |
| 8.5M keys · same file ×8 | 892.10 | 352.03 | 847.83 | 478.46 |
| 100M distinct · ordered | 14,921.03 | 886.44 | 1,977.84 | 3,553.27 |
| Cold startup · first Parquet open | 0.335 | 0.344 | 45.821 | 14.169 |
| Cold five-row answer · process exit | 0.812 | 0.850 | 51.612 | 20.183 |

The four engines took turns on the same four CPUs in one 5 GiB guest,
eight balanced rounds per query. Cold starts use one CPU and 48 launches
with the executable and input absent from the guest page cache.
On ordered 68M keys, cumulative local file output fell from **520.75
to 8.73 MiB**. Iceblood remained faster on both 68M layouts. The new
reader can write more on duplicate-heavy data. Skew and too many output
groups can still trigger a serial replay. No R2 reads or writes.

On the original 36 queries, summed medians increased **5.9%** versus
the previous native build. The geometric mean increased 1.2%. We
[retested the six flagged queries](benchmarks/results/partitioned/README.md#did-familiar-queries-regress)
for 16 more rounds with all four executables. None repeated a slowdown
above 5% on elapsed or CPU time. The table retains the first pass.

#### Earlier sorted replay study

The following measurements used the 85,056-byte `external` executable.
They predate the partitioned spill and the wider frontend.

**The original 36 queries stayed within 0.1% in total.** The
[new boundary tests](benchmarks/results/external/README.md) include cases
the previous reader refused. ZeroDuck answered 54 of 61, up from 49.
DuckDB and Iceblood answered all 61. One indivisible key over 1 MiB and
six unsupported filter shapes remain.

| Native local SQL · ms | Previous `adaptive` | Core `external` | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 36 original queries | 6,196.18 | 6,202.40 | 18,719.76 | 8,580.45 |
| 1,048,699 distinct signed keys | 12.60 | 13.37 | 55.76 | 14.08 |
| Same files, distinct measures per group, top 10 | Refused | 452.10 | 87.78 | 68.23 |
| 68,000,123 distinct keys, ordered¹ | Refused | 10,226.08 | 1,535.82 | 610.88 |
| Same keys, permuted¹ | Refused | 9,646.57 | 1,892.46 | 462.45 |
| Cold startup to first Parquet open | 0.279 | 0.285 | 43.841 | 13.279 |
| Cold five-row query to exit | 0.740 | 0.744 | 49.082 | 18.774 |

Matched native processes in a 5 GiB ARM64 Linux guest. Four CPUs for local
queries, one for 24 cold starts with executable and input pages evicted
in Linux. Other caches may be warm. The first row sums medians over
eight runs per query. The next two are medians over ten and eight runs.
¹ Each 68M trial is one observation with the local scratch limit raised
to 1,280 MiB. The serial fallback trades speed for bounded state and
used about 521 MiB of local filesystem output. [All inputs, writes and
repeat timings](benchmarks/results/external/timings.md).

#### Earlier grouped count and join study

The [previous direct SQL comparison](benchmarks/results/adaptive/README.md)
uses the same local Parquet inputs in a Linux ARM64 guest with four CPUs
and 5 GiB. Each engine must match the expected answer before timing. The
first two rows sum medians over 16 fresh processes per query. The
other rows are individual medians in the same guest.

| Local SQL · ms | `sparse` | `adaptive` | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 18 single-table queries | 4,546.39 | 4,348.94 | 12,953.09 | 6,277.99 |
| 18 aggregate joins | 1,062.25 | 1,064.50 | 3,235.87 | 1,489.75 |
| Group 4,096 IDs spaced by 2³² | 115.72 | 15.80 | 30.67 | 4.60 |
| Join 131,073 distinct build keys | Refused | 14.92 | 37.24 | 9.04 |
| Join 131,073 distinct output labels plus NULL, LIMIT 3 | Refused | 93.86 | 42.47 | 5.91 |

The sum of medians fell 3.5% across the 36 original queries. Individual
timings vary. The [per-query table](benchmarks/results/adaptive/timings.md)
includes slower cases and repeat runs. Having many output groups is
expensive because ZeroDuck combines all contributions before LIMIT.

On a separate **one-CPU cold start** the native processes took 0.28 ms,
43.98 ms and 13.76 ms respectively for the `adaptive` build, DuckDB and
Iceblood up to the first Parquet open. The five-row query finished in
0.75 ms, 49.40 ms and 19.58 ms.
These medians cover 24 starts per engine with executable and input pages
evicted in Linux. Other caches can remain warm.

#### Earlier sparse join study

**What if IDs are far apart?** The [join comparison](benchmarks/results/sparse/README.md)
used identical local files, four CPUs and 5 GiB in one Apple Linux ARM64
guest. Each cell sums per-query medians across 24 fresh native processes per
query. All engines matched the expected answers before timing.

| Join checks · ms | ZeroDuck `text` | ZeroDuck `sparse` | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 14 wide-key controls | 943.54 | 118.21 | 579.44 | 193.40 |
| 8 narrow-range controls | 52.22 | 51.17 | 340.05 | 94.63 |
| 18 original aggregate joins | 1,070.63 | 1,063.03 | 3,265.74 | 1,505.85 |

Two regular strides account for much of the wide-key gain. Random IDs
also improved, from 25.77 to 8.36 ms for the scalar join. Iceblood still
won the grouped lineitem query. All three engines passed 180 transformed
queries. The `sparse` build refused 131,073 distinct dimension keys.
The current reader, DuckDB and Iceblood returned the complete result.

#### Earlier recordings with the `text` reader

The [interactive comparison](https://kamikaz1k.github.io/zeroduck/benchmarks.html)
separates hosts, startup, the public shell and repeated requests.
The [GitHub ARM64 run](benchmarks/results/hosted/README.md) checked 6,588
timings on 201 local Parquet files using a Neoverse V3, four CPUs and
5 GiB. Here are sums of per-query medians across 18 scans and 18 joins.

| GitHub Linux ARM64 · 2 January 2027 UTC | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|
| New native process, 12 rounds | 4.804 s | 10.924 s | 4.886 s |
| Session, second request, 6 rounds | 4.921 s | 9.270 s | 4.651 s |
| Session, third request, 6 rounds | 4.919 s | 9.308 s | 3.374 s |
| Session, fourth request, 6 rounds | 4.916 s | 9.301 s | 3.364 s |

Each session repeats identical SQL. ZeroDuck’s prompt launches a new
reader for each request. DuckDB and Iceblood keep their engines open.
In a separate absolute-path comparison, the public `./zeroduck` command
took 7.663 s, its native reader 4.940 s, DuckDB 11.153 s and Iceblood
4.893 s. File handling and reuse can both change the ranking.

**How far do the results travel?** The original joins all have contiguous
dimension keys. In [independent controls](benchmarks/results/holdout/README.md),
the previous ZeroDuck reader led 14 of 16 household power scans and 4 of 14 join cases.
Iceblood led the remaining cases. The [workload review](benchmarks/single_node/GENERALIZATION.md)
explains the limits of this sample and the [runbook](benchmarks/hosted/README.md)
explains how to reproduce it.

#### Apple Silicon guest

The [matched runs](benchmarks/results/single_node/README.md) use the
previous `text` reader and two release CLIs in an eight-CPU ARM64 Linux guest.
Cold startup for `sparse` has yet to be measured.
Cold startup ends at the first observed open of a five-row Parquet file.
Before each of 72 fresh launches, Linux reported zero file pages resident
for the executable and input. The host, libraries and VM may be warm.

| Metric | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|
| Executable bytes | 74,204 | 75,508,568 | 32,242,944 |
| Cold startup, median / p95 | 0.281 / 0.449 ms | 45.344 / 60.418 ms | 14.466 / 18.319 ms |
| Cold query through exit, median | 0.741 ms | 50.813 ms | 20.290 ms |
| 18 single-table queries, open sessions | 2.773 s | 6.689 s | 3.985 s |
| 18 aggregate joins, open sessions | 0.661 s | 1.812 s | 1.084 s |

The two suites sum six-run per-query medians on eight CPUs after one
warm-up per connection. The ZeroDuck prompt still starts a reader for
each statement. DuckDB uses CSV and Iceblood uses Arrow IPC. This is a
selected SQL subset on local files. DuckDB and Iceblood do more than the
small native reader.

**Historical shell measurements.** The `./zeroduck` command took 4.016 ms
to first open in the cold test. In a separate run with fresh processes
and absolute paths, the 18 single-table queries took 4.67 s through the
shell, 2.82 s for the native reader, 7.82 s for DuckDB and 3.76 s for
Iceblood. The launcher resolves every path before execution. On one
100-file grouped count it took 120.5 ms versus 3.0 ms for the native
reader, 103.6 ms for DuckDB and 15.0 ms for Iceblood.
The [measurement guide](benchmarks/single_node/README.md)
covers path handling, file cache controls and separate one-CPU runs.

### Historical comparison

The comparison below used the earlier `shared` build.

| Direct Parquet reads | ZeroDuck | DuckDB 2.0.1 | Summed speedup | Geometric mean | At least 2× |
|---|---:|---:|---:|---:|---:|
| [18 primary SQL queries](benchmarks/results/sql/archive.tsv) | 5.144 s | 10.399 s | **2.02×** | 2.55× | 11/18 |
| [14 additional queries](benchmarks/sql/other.tsv) | 1.454 s | 2.215 s | **1.52×** | 1.81× | 4/14 |
| [18 aggregate joins](benchmarks/sql/joins/cases.tsv) | 0.771 s | 1.905 s | **2.47×** | 2.71× | 14/18 |

These are three separate warm comparisons on one Apple Silicon Mac with
an eight-vCPU Linux guest. Both engines parsed, bound, planned and ran
the same SQL and wrote CSV. ZeroDuck launched per statement. DuckDB
used a resident CLI with the join views created before timing. Times
sum per-query medians. The geometric mean and 2× counts use the
median paired speedup of each query.

**How reliable is 2×?** The primary 18 reached 2.41× and 1.92× in
two campaigns under heavy host load. Pooling the samples gives
**2.02×**. Taking medians within each run before adding the times
gives **1.83×**. Removing the URL substring scan gives **1.51×**.
Running all 18 back to back, ZeroDuck was faster in 23 of 24 passes,
with a **1.93×** median and 10 passes reaching 2×.
Excluding eight short synthetic joins leaves **2.39×** on the longer ten.
See [all trials and their limits](benchmarks/results/sql-compact/README.md).

**Did sharing slow anything down?** Against the previous buffered
reader, elapsed time on the 18 joins changed by +1.3%, −1.9% and
+0.2% in matched trials. Two copies of the same executable differed by
2.6% in a control. We found no clear overall regression. Three queries
lost time in all three trials. Shared matched 2,383 generated queries
against DuckDB, passed six large-count checks and rejected all 521
unsupported cases. [Local proofs](verification/README.md#sql-inner-joins)
cover selected operations. Whole-reader verification remains open.

The [size chart](PROGRESS.html#size) and [per-build table](benchmarks/results/sizes/README.md)
track 68 Linux ARM64 builds. ZeroDuck grew from **48,740 bytes** before
SQL to **57,008 bytes** with SQL and **82,576 bytes** with joins. Sharing
cut the extra cost of joins by **32.7%**. The DuckDB 2.0.1 CLI we timed
is **75,508,568 bytes**. It includes a shell and a much broader database.
The file size ratio is 1,018×. Comparing only file bytes in ELF load
segments gives 768×. Neither figure measures query memory or speed.

[Why the size gap shrinks at runtime](benchmarks/results/footprint/README.md)
profiles the **bounded baseline**. Across the 18 joins, DuckDB
dispatched 1.90× as many user-mode instructions in QEMU and took 1.58×
as long by summed medians in separate native runs. [Explore all 22
baseline traces](PROGRESS.html#dispatch).

[Watch one SQL query run](https://kamikaz1k.github.io/zeroduck/) ·
[Explore the instructions](https://kamikaz1k.github.io/zeroduck/explore.html)

The [worker study](benchmarks/results/sql-join-balance/README.md)
compares earlier readers with DuckDB. On ten longer joins the buffered
reader and DuckDB each kept about 7.7 of eight CPUs busy. Buffered used
60% less CPU time and finished in 644 ms versus 1,612 ms by summed medians
in that separate experiment. [Compare worker balance, scaling and two
concurrent clients](PROGRESS.html#joinBalance).

## Try SQL in a minute

### Local files on Linux ARM64

Build and query [five orders](examples/orders.sql). The setup script
verifies the ZeroLang 0.14.1 packer and downloads it if missing. Building
requires Bash and either GitHub CLI or curl.

```sh
git clone https://github.com/kamikaz1k/zeroduck.git
cd zeroduck
bash examples/setup.sh --native
bin/zeroduck -q 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;' examples/orders.parquet
# 3,100
bin/zeroduck -q 'SELECT COUNT(*), SUM(amount) FROM t WHERE amount >= 50' sample.parquet
# 2,131
bin/zeroduck --sql 'SELECT count(*) FROM t' -- examples/orders.parquet examples/orders.parquet
# 10
```

Supply one SQL string and at least one local file. Each path contributes
once, including duplicates. A glob such as `data/orders/*.parquet` works
for compatible shards. Put the options first and use `--` before a path
starting with a dash. Use `FROM t` to query the supplied files. If you spell
out paths in `read_parquet(...)`, match the argument bytes and order
exactly. The executable never opens additional files named by SQL.

### Prompt, samples and other hosts

For an interactive prompt or Docker, run the following from the checkout.
On macOS and Linux x86-64 the adapter needs Docker with Linux ARM64
support. The first run may pull the container image. You can also build
with `--native` on these hosts and run the resulting ELF in an existing
Linux ARM64 VM.

```sh
bash examples/setup.sh
./zeroduck
```

```text
zeroduck> SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;
3,100
zeroduck> SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id = 1050;
1,NULL
zeroduck> SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id > 1200;
0,NULL
zeroduck> select count(distinct region) from t;
2
zeroduck> SELECT region, count(*) n FROM t GROUP BY region ORDER BY n DESC;
"CA",3
"US",2
zeroduck> SELECT sum(amount), min(amount), max(amount) FROM t WHERE starts_with(region, 'C');
200,80,120
zeroduck> .quit
```

The first number counts matching rows. The second sums non-NULL amounts.
Customer 1050 has a row with a missing amount. Both an empty input to SUM
and an all-NULL input give NULL. Use the up arrow to recall a query,
`.help` for examples and `.quit` or Ctrl-D to exit.

The adapter accepts the same one-shot flags. With no files it uses
`examples/orders.parquet`. For a prompt over multiple shards, run
`./zeroduck data/orders/*.parquet`.

### Stream a file list

Use `--files-from` for one query over a trusted, immutable set of local
Parquet files. The file list replaces individual shell arguments. The
reader parses SQL once and reads paths in 64 KiB blocks. A scalar query
keeps a running total. A grouped count can spill to local disk.

The first line of [`examples/orders.paths`](examples/orders.paths) declares
how many paths follow. Relative paths start in the list’s directory.
Each occurrence counts, including duplicates.

```text
2
orders-a.parquet
orders-b.parquet
```

Run both examples from the project root after [setup](#try-sql-in-a-minute).

```sh
./zeroduck --files-from examples/orders.paths \
  -q 'SELECT count(*),count(amount),sum(amount),min(amount),max(amount) FROM t'
# 100000,94117,-4678,-100,100

./zeroduck --files-from examples/orders.paths --groups-in-memory 8192 --stats \
  -q 'SELECT customer_id,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT 5'
# NULL,2440
# 1,1
# 2,1
# 3,1
# 4,1
```

The second query counts 97,561 groups with space for 8,192 non-NULL keys.
`--stats` writes [eight counters](engine/sql/stream/README.md#limits-and-reporting)
to stderr. This example wrote 12 sorted batches and used about 3 MiB of
temporary space. It kept the NULL count separately. To stream the list on
stdin, pass `--files-from -` with paths relative to the current directory.

**Why exact ranking needs every count.** When a new key would overflow the
table, the reader writes sorted pairs of key and count to scratch. It
merges up to eight batches at a time and adds matching keys. Only then
can it discard low-ranked totals. On the 49-file SF1 sample, keeping
each file’s top ten first [missed all ten global winners](benchmarks/results/tpch/EXECUTION.md).
The [interactive example](https://kamikaz1k.github.io/zeroduck/streaming.html)
lets you inspect each file and change the memory budget.

| Same input list, warm local Parquet | ZeroDuck | DuckDB 2.0.1 |
|---|---:|---:|
| 65,537 distinct files of 64 rows each, all 196,612 counts | 542 ms | 7.08 s |
| 49 SF1 files, top ten of 200,000 parts | 411 ms | 205 ms |

Medians on one Linux ARM64 core include startup, SQL, list handling and
CSV output. Tiny files magnify per-file costs. DuckDB led on the larger
files when its groups fit in memory. In a separate test, ZeroDuck read
**one million occurrences of one file** in 4.19 s. These tests used local
storage with the index off. [Full timings, limits and failures](benchmarks/results/stream/README.md).

**Limits.** This serial reader handles scalar aggregates and `COUNT(*)`
grouped by one signed integer. Joins, DISTINCT, byte grouping and remote
index discovery are outside this mode. The default permits 131,072 non-NULL
keys in memory and 256 MiB of scratch. Smaller queries write no scratch.
Set `--scratch-mib 0` to forbid spill. Scratch needs Linux `O_TMPFILE`
support. On macOS, streaming uses a cached Apple Containers image when
available and otherwise tries Docker. The launcher mounts the list’s
directory read-only. Keep the files beneath it. **Use output only if the
process exits successfully.**

Run `bash tests/sql/stream.sh` for a quick check with the bundled files.
The [full suite](benchmarks/stream/README.md) compares every result with
a reference, exercises cancellation and disk exhaustion, and includes
[12 local instruction proofs](verification/README.md#streaming-query-execution).
Whole-reader verification remains open.

### Join two Parquet tables

Bind a dimension as `d` and one or more fact files as `t`. Try the
[customer segments](examples/customer_segments.sql) with the bundled orders.

```sh
bin/zeroduck --dimension examples/customer_segments.parquet -q \
  'SELECT d.segment_id, count(*), sum(f.amount)
   FROM t f JOIN d USING (customer_id)
   GROUP BY 1 ORDER BY 1' examples/orders.parquet
# 10,2,100
# 20,2,219
# 30,1,NULL
```

Customer 1000 belongs to both segments 10 and 20. Both get the same
order. Segment 30 has one order with a NULL amount. The two missing
customer IDs do not match. For the prompt, run
`./zeroduck --dimension examples/customer_segments.parquet`.
You can also self-join a single file without a second binding.

```sh
bin/zeroduck -q 'SELECT count(*), sum(a.amount) FROM t a JOIN t b ON a.customer_id=b.customer_id' examples/orders.parquet
# 4,199
```

See [SQL joins](engine/sql/README.md#inner-joins) for the supported
filters, aggregates and limits. The join returns aggregate results only.

### Bound scratch and rescans

On a direct local query, use `--scratch-mib` to cap the combined lengths
of the two private temporary files and `--max-replays` to cap additional
scan attempts. For example, the following query allows 64 MiB of local
scratch and one additional scan.

```sh
bin/zeroduck --scratch-mib 64 --max-replays 1 -q \
  'SELECT customer_id,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1' \
  examples/orders.parquet
```

The default is 256 MiB and no explicit replay cap. Zero disables each
operation independently. A query that fits never opens a scratch file.
Use immutable inputs through exit. Replays reopen local paths and may
multiply bytes read. Query scratch stays on local disk. Budget exhaustion
returns a failure, never a successful partial answer.

The [fallback rules](engine/sql/adaptive/README.md) cover one integer
key with `COUNT(*)` and the existing integer inner aggregate joins.
A join can exceed 131,072 distinct dimension keys by scanning the facts
once per accepted window. The new output merge preserves duplicates,
NULL groups, sums and extrema. Text groups, grouped DISTINCT, more general
joins and explicit LIMIT bounds remain separate [capacity gaps](benchmarks/analytics/CAPACITY.md).

### Other SQL features

**The SQL subset covers all [18 benchmark queries](benchmarks/sql/cases.tsv).**
Use `COUNT(*)`, exact `COUNT(DISTINCT key)`, integer aggregates, byte
predicates, multiple filters, grouped counts and ranked limits. Keywords
and column names accept mixed ASCII case. The [SQL reference](engine/sql/README.md)
describes supported combinations and limits. Row projection, arbitrary
expressions, outer joins, CTEs and windows are still out of scope.

Submit one statement per line in the prompt. A final semicolon is optional.
An invalid query prints an error and leaves the prompt open. When piping
lines to `./zeroduck`, a rejected line gives status 2 even if later lines succeed.
Use `-q` for one SQL string, including multi-line statements.

Bash handles the prompt, line framing and file mounts. The [ZeroLang
frontend](engine/sql/frontend.hex) tokenizes the input, binds names using
the Parquet schema and picks a plan. A fresh native process runs each
statement. Docker starts once per prompt. There is no DuckDB fallback.
The [SQL measurements](benchmarks/results/sql-compact/README.md) include parsing
and planning on both sides. The [positional reader](#query-one-sharded-table)
and [experimental session reader](#several-requests-in-one-process) have
separate interfaces and results.
Use trusted files only. See [what the proofs cover](verification/README.md).

### Query Parquet files hosted on GitHub

The [sample catalog](examples/github-blobs.txt) pins four Git blobs by
object ID, byte count and SHA-256. All four public fixtures work without
a GitHub login. The launcher uses an authenticated GitHub CLI if available
and falls back to curl when signed out. It downloads each missing blob
**in full**, verifies it, then gives the reader a local path. There are no
range requests during a query. The reader does not handle GitHub credentials.
Use only sources you trust.

```sh
./zeroduck --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;' github:orders
# 3,100

./zeroduck --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 49000;' github:orders-a github:orders-b
# 49756,-1285

./zeroduck -q "SELECT count(*), sum(amount) FROM t WHERE customer_id >= 49000 AND region = 'CA'" github:orders-a github:orders-b
# 9952,-449

./zeroduck -q 'SELECT count(DISTINCT customer_id) FROM t WHERE customer_id BETWEEN 49990 AND 50010' github:orders-a github:orders-b
# 21

# Use the five sample IDs as a lookup table against both large shards.
./zeroduck --dimension github:orders -q \
  'SELECT count(*), sum(t.amount) FROM t JOIN d USING (customer_id)' \
  github:orders-a github:orders-b
# 4,231

# Start a prompt on those same two cached files, with downloads disabled.
ZERODUCK_OFFLINE=1 ./zeroduck github:orders-a github:orders-b

# The positional reader accepts the same names.
./table region eq :CA amount @ github:orders-a github:orders-b
# 20000,-1007,18823,-100,100,-1007/18823
```

`github:orders` is the small demo. `github:sample` contains only `amount`.
`github:orders-a` and `github:orders-b` are [synthetic shards](examples/make_shards.py)
of 50,000 rows each with five row groups, missing values and signed amounts.
None contribute to the timed results. Cached copies under `.build/github/`
are rechecked before use. A damaged or missing entry fails in offline mode.

To add your own small trusted fixture, commit and push the Parquet file
to a GitHub repository you can read. From that checkout, run
`git ls-tree -l HEAD -- path/to/file.parquet` for the Git blob ID and
byte count, and `shasum -a 256 path/to/file.parquet` for the checksum.
Add a row to `examples/github-blobs.txt` in the same format. Use
`github:your-alias` on the command line. The path is a display label.
The [GitHub blob endpoint](https://docs.github.com/en/rest/git/blobs#get-a-blob)
selects a particular object, independent of branch changes. Keep large
benchmark data outside Git. See [GitHub's file size guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

### Package the small demo

To carry both SQL readers, the prompt, [quickstart](DEMO.md), orders
and customer segments, create a source archive from the committed revision.
This omits the research history, large test shards and downloaded tools.

```sh
mkdir -p output
git archive --format=tar.gz --prefix=ZeroDuck/ -o output/ZeroDuck-demo.tar.gz HEAD \
  LICENSE DEMO.md zeroduck table engine/repl.sh engine/table.hex examples/setup.sh \
  engine/sql/reader.hex engine/sql/frontend.hex engine/sql/join engine/join-by.hex \
  engine/sql/adaptive engine/sql/stream \
  examples/customer_segments.sql examples/customer_segments.parquet \
  examples/github.sh examples/github-blobs.txt examples/orders.parquet examples/orders.sql
```

Extract it into a new directory and follow `ZeroDuck/DEMO.md`.

```sh
demo=$(mktemp -d)
tar -xzf output/ZeroDuck-demo.tar.gz -C "$demo"
cd "$demo/ZeroDuck"
bash examples/setup.sh
./zeroduck
```

After setup, the bundled example works offline. The optional GitHub
inputs need a network connection on the first download.

### Extract the test files from Git

`git archive` reads a local commit, so this also works offline after
cloning. The small Parquet fixtures are regular Git blobs. No benchmark
dataset or Git LFS download is required.

```sh
fixtures=$(mktemp -d)
git archive HEAD examples/orders.parquet sample.parquet | tar -x -C "$fixtures"
./zeroduck --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000' "$fixtures/examples/orders.parquet"
# 3,100
```

## Secondary indexes for Parquet

[Explore a changing index](https://kamikaz1k.github.io/zeroduck/secondary-index.html) ·
[Local SQL examples](engine/index/README.md) ·
[Iceberg study](benchmarks/census/STUDY.md#read-a-pinned-version-with-sql) ·
[Correctness plan](INDEX-VALIDATION.md) ·
[Bounded scale plan](TPCH-PB-PLAN.md) ·
[Local TPC-H samples and Lance comparison](benchmarks/results/tpch/README.md)

For a selective query, most of the time can go into fetching rows that
will be discarded. ZeroDuck's experimental secondary index maps an integer
value to the Parquet row groups that **might** contain it. The reader
fetches selected data from those groups and runs the original SQL.
A Parquet row group is a block of rows in one file. A SQL `GROUP BY`
combines rows with the same key across files. For that second task,
the [streaming reader](#stream-a-file-list) can save partial counts on local
disk. The remote reader now feeds those same spill and merge routines
as the index finds matches.

### Split one query across local workers

The experimental `--local-pin` mode runs a single aggregate on several
Linux ARM64 readers. Each worker reads a batch from one pinned snapshot
and sends **all** of its group counts to the final merge. A key that
comes second on every worker can win globally. A retried batch contributes
once. Both workers and the merge can spill to disk.

After [preparing the small local fixture](benchmarks/scatter/README.md#try-the-small-example),
run the following from the same shell.

```sh
./zeroduck --local-pin "$sample/first/pin" --readers 4 --batch-files 1 \
  -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1'
# 42,48
```

The input is a trusted local study directory. Use a single `feature_id`
equality with `COUNT(*)`, `SUM(value_count)`, both or a grouped count.
Use `--scan` to stage all ranges and `--stats` to inspect the work.
ZeroLang plans, reads, aggregates, merges and ranks. Python handles
task delivery, integrity checks, retries, staging and process I/O.

On one 45-file CELLxGENE query the one-, two- and four-reader medians
were **442, 258 and 207 ms**. DuckDB 2.0.1 using the same index took
541, 455 and 354 ms. Its four-thread original SQL took 1.15 s.
The [86 completed local trials](benchmarks/results/scatter/README.md)
include a second study of a 1.009 PB logical layout backed by three
repeated files. One direct DuckDB sample on one CPU was interrupted
for disk space. The initial run had different four-CPU results. Inspect
both runs before using these numbers for sizing.
The same [packaged worker](benchmarks/scatter/README.md#worker-package-and-cloud-boundary)
passed 26 isolated command and handler invocations. The separate
[R2 experiment](#resume-a-private-r2-query) can also recover after losing
the coordinator.

### Query an index through a worker pool

In this experimental mode, the coordinator reads the index and sends
each worker permission to fetch its assigned Parquet ranges. The worker
returns a compressed partial directly. **Queries never write intermediate
results to object storage.** The same ZeroLang worker ran in the AWS Lambda
Runtime Interface Emulator and Kubernetes pods using EKS Distro. These
[local tests](benchmarks/results/platforms/README.md) used AWS Emulator
storage on one Mac. Managed AWS and physical host loss remain untested.

**Optional distributed reducers.** Four dedicated Linux ARM64 workers can
read the selected groups and then merge their own share of the keys.
The [million-group top ten](benchmarks/results/platforms/reducers.md)
went from 270 to 173 ms in ZeroDuck and 374 to 333 ms in DuckDB when
moving from one merger to four. A selective CELLxGENE query got slower
with four, so a single coordinator merge stays the default.

The [distributed SQL preview](engine/sql/exchange/README.md#distributed-sql-on-pinned-tables)
adds exact distinct counts, ordered keys, repeated matches and ranked
counts of inner-join matches. Each input is pinned. Use `JOIN t` for a
second filter at the same version or `JOIN u` with a second receipt.
This example uses a [configured dedicated pool](engine/sql/exchange/README.md#deployment-boundary).

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin left.json --right-pin right.json --distributed-sql --reducers 4 --stats \
  -q 'SELECT COUNT(*) FROM t a JOIN u b ON a.cell_id=b.cell_id WHERE a.feature_id=-7 AND b.feature_id=2085'
```

Both inputs need the indexed three-column INT32 schema and the same
object-store origin. Each side can use `cell_id` or `value_count`.
Use the same flags and pins to rank keys by their number of matches.

```sql
SELECT a.cell_id,COUNT(*) n FROM t a JOIN u b ON a.cell_id=b.cell_id
WHERE a.feature_id=-7 AND b.feature_id=2085
GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10
```

**Long queries.** The [staged pool](benchmarks/results/platforms/rounds.md)
ran **102,425 tasks over 409,700 physical Parquet files** with 256
active task records. This stress test used small two-row files and a
local HTTPS service. One exact distinct count took 12m 28s for ZeroDuck
and 26m 43s for DuckDB under the same resource limits. Both read 152.6 MB
in 435,923 GETs with zero object writes. Total Linux network traffic reached
2.02 GB and 2.04 GB. See the [network breakdown](benchmarks/results/platforms/rounds.md#where-the-network-traffic-went).

The old 1,024-task ceiling now applies to the active batch. Set
`--stage-tasks` from 1 to 1,024 (default 256) and
`--peer-timeout-s` from 1 to 86,400 (default 180). Read, transfer,
distinct-key state, spill and output budgets still apply. Optional
`--peer-replay` permits one restart from the same pins after confirmed
worker state loss, charging both attempts to the original budgets.
Queries write no state to object storage. A [late-loss test](benchmarks/results/platforms/rounds.md#failure-cost)
repeated all 1,025 tasks and doubled GETs from 4,365 to 8,730.
A lost coordinator still requires intervention in this mode.

**Changing the pool during a query.** The optional
[worker protocol](benchmarks/platforms/MEMBERSHIP.md) accepts a changing
set of one to four readers. An external controller chooses the replica
count. A retiring worker stops taking new reads and serves its counts
until the merger accepts them. Wait for the matching release receipt
before stopping the process. Merge owners stay in place.
`--auto-batch` can group small inputs by projected bytes and requests.
For long single-input jobs, `--retry-reader` can recover one confirmed
loss of a reader that does not own a merge. It acts between waves using
surviving merge runs and up to 8 MiB of serialized task descriptions
in coordinator memory. It writes no recovery journal.

In the [local comparison](benchmarks/results/platforms/capacity.md),
starting three additional readers and retiring them during a query cost
**zero extra GETs**. With four processes already warm, changing which
ones could take work raised p95 from 509 to 555 ms for ZeroDuck and
1,110 to 1,145 ms for DuckDB 2.0.1. Both engines ran inside the same
pool. On 641 short files, automatic packing cut total network traffic
by about 30% in each engine. Both still made 655 GETs. On an 84 MB
read, the same rule saved only 0.15% of traffic. On CELLxGENE it raised
p95 by 4.1% for ZeroDuck and 6.3% for DuckDB versus the best fixed
setting. It remains optional.

All 634 answers matched the reference. In six forced losses just before
the final task, each query repeated 64 of 1,025 tasks. That added **256
GETs and 62,976 bytes** to the healthy read. The index was read once.
No query wrote to object storage.

The [local benchmark](benchmarks/results/platforms/mirror.md)
uses one read-only Linux volume for the HTTPS mirror. Workers get the
same byte ranges over the network and keep separate scratch disks.
The trials use one host. Independent machine failures, a production
Kubernetes controller and cloud billing remain unverified.

The default window also applies to large grouped counts. By default, each reducer
has 24 MiB for retained counts shared across both inputs. A
single uncompressed run holds at most 1,572,861 keys. The final merge
and output each use a separate 64 MiB budget. See the [large query
settings](engine/sql/exchange/README.md#running-past-1024-tasks) before
raising the read and time limits.

**Large key sets.** With [private scratch disks](engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys)
on the dedicated coordinator and each worker, add `--peer-disk-mib 3072`
to a distributed SQL query. For larger answers also set `--result-mib 256`.
Counts can then outgrow RAM. Each reducer keeps up to 511.75 MiB of
counts across its inputs. [These temporary local writes](benchmarks/results/platforms/spill.md)
never update the index or save a recovery checkpoint. Object storage
stays read-only. The pool can still exhaust a disk, memory, exchange
or answer budget.

On the local HTTPS mirror, two reducers handled **over ten million
distinct keys apiece**, each under a 256 MiB memory limit. Listing every
distinct key took **7.18 s in ZeroDuck and 19.61 s in the DuckDB
control**, including delivery of 177 MB to a local client. That query
wrote 2.38 and 3.41 GB respectively to local disk. An earlier build hit
the memory limit in both engines. See the [92 complete answers, another
join where ZeroDuck wrote more, and the limits of this test](benchmarks/results/platforms/spill.md).

With the same total CPU and memory limits, the [million-key ranked
join](benchmarks/results/platforms/rounds.md#correctness-cases-that-would-expose-early-pruning)
took **235 ms in ZeroDuck and 401 ms in DuckDB** at the median of
five trials. On the [3.60 GB CELLxGENE snapshot](benchmarks/results/platforms/rounds.md#real-rows-and-uneven-joins),
ranking matches on values between two filters took **1.21 s and 1.51 s**
on a local HTTPS mirror. These are indexed reads in the same harness.
They exclude startup and final delivery to the caller.

The [earlier operator comparison](benchmarks/results/platforms/relations.md)
uses the same planner, transport and final merge for both engines.
It measures DuckDB inside this pool, separate from standalone DuckDB.
On a local emulator, four reducers joined a million distinct keys to
another table and returned counts for 13 keys in **298 ms for ZeroDuck
and 563 ms for DuckDB** at the median. Returning every distinct key
instead of a count can cost more in network traffic than reading the
indexed Parquet ranges.

In the [matched worker study](benchmarks/results/platforms/compute.md)
four Linux ARM64 workers ran an indexed top ten over 1.35 billion
CELLxGENE rows. The local HTTPS median was **251 ms for ZeroDuck and
311 ms for DuckDB**. Sharing a simulated 32 MiB/s with 25 ms per GET
brought both engines to about 3.7 seconds. Each used 48 GETs, 101.27 MB
and zero storage writes. This compares both SQL engines in the same
indexed pool. The [earlier real R2 reads](benchmarks/results/elastic/README.md)
used a Mac relay.

In [bursts of seven queries](benchmarks/results/platforms/compute.md#timings),
up to four workers per query gave the highest throughput. Sharing the
32 MiB/s limit reduced the gap from 17.16 vs 10.72 queries per second
on local HTTPS to 1.28 vs 1.25. First come, first served remains the
default. [Limited priority](benchmarks/results/platforms/compute.md#queue-ordering)
can help short requests and make larger ones wait longer.

After [starting the local lab](benchmarks/platforms/README.md#start-a-local-lab),
choose the Lambda runtime or pod service. Put `--worker-pool` first.

```sh
dir=.build/platforms/lab
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1'
./zeroduck --worker-pool "$dir/lambda.json" --pin "$dir/pin1/ticket" --stats -q "$sql"
# 42,48
./zeroduck --worker-pool "$dir/pod.json" --pin "$dir/pin1/ticket" \
  --readers auto --deadline-ms 350 --max-calls 32 --stats -q "$sql"
# 42,48
```

The default is up to four slots. With a Linux coordinator and four local
Lambda emulators, ZeroDuck's median was **49 ms** versus **103 ms** for
DuckDB 2.0.1 using the same index. Automatic sizing used 29% less mean
worker time for ZeroDuck and increased the median to 80 ms. These are
42 synthetic queries per configuration, including misses. A target is
advisory. The separate [million-group study](benchmarks/results/platforms/README.md#s19-equal-resource-limits)
reports both the earlier slow ZeroDuck merge and the equal-limit rerun.

The [worker guide](benchmarks/platforms/README.md) covers the SQL subset,
Python orchestration, deadline and byte controls, sharing slots between
queries, optional disk recovery and setup. Each CLI process owns its own
pool. Reuse [SharedPool](benchmarks/platforms/shared.py) in a single Linux
coordinator to enforce a combined budget. By default those counters live
in memory. The optional [pool ledger](benchmarks/platforms/README.md#keep-a-read-budget-across-process-restarts)
retains the number of attempts, GETs, bytes and unresolved slots on a
private disk. It does not store partial results. The [roadmap](TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers)
tracks the remaining deployment work.

The native Linux coordinator can [restart a killed query
process](benchmarks/platforms/README.md#recovery-on-the-same-disk) with
`--checkpoint-dir` and `--restart-limit 1`. In 12 local crash tests,
both engines returned the original 12,011 row IDs while the Iceberg table
changed. Checkpointing is optional. It needs the same private disk and
the original files. The shared pool can also [check a worker's completion
ticket](benchmarks/platforms/README.md#release-a-slot-after-a-lost-acknowledgement)
before reusing a slot after reply loss.

### Resume a private R2 query

[Isolated workers](benchmarks/elastic/README.md) read an existing index
and Parquet ranges. They send counts directly to the coordinator.
**Ordinary reads and optional local recovery make zero R2 writes.**
Worker loss can trigger a retry in both modes. If the coordinator itself
dies, the default is to run the query again.

After [preparing the ARM64 guests and private pin](benchmarks/elastic/README.md#run-a-query),
select one to four workers. Omit worker settings to use the single reader.

```sh
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=2085 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10'
./zeroduck --r2-pin "$PIN" --readers 4 --stats -q "$sql"
```

To keep progress, choose a fresh directory on the coordinator's disk.
Restart with that same directory. A completed replay checks the index but
launches no workers and reads no Parquet. Keep the original snapshot
available. The directory contains private query data until you remove it.

```sh
mkdir -p .build/elastic
work=$(mktemp -d .build/elastic/query.XXXXXXXX)
./zeroduck --r2-pin "$PIN" --readers 4 --checkpoint-dir "$work/job" --stats -q "$sql"
./zeroduck --resume-job "$work/job" --stats
```

On the 45-file CELLxGENE snapshot, the indexed query fetched **101.27 MB
in 48 GETs** on both ZeroDuck and DuckDB 2.0.1. Reading every range
transferred 3.60 GB. The earlier optional R2 checkpoint experiment made
72 GETs and 33 PUTs on the indexed query. A separate synthetic query with
1,048,577 groups transferred 5.44 MB through R2 and 16.78 MB of ZeroDuck
worker replies on local pipes. `--compress-partials` reduced those replies
to 1.84 MB. Across hosts, budget for that transfer too.

This runs on one Mac with isolated Linux VMs. The Mac relays requests.
Guests have no bucket credentials, network access or data mounts. Both
engines use the same external index and task splits. The separate
[remote checkpoint experiment](benchmarks/elastic/README.md#earlier-remote-checkpoint-experiment)
requires explicit opt-in and retains objects. See the
[measurements and limits](benchmarks/results/elastic/README.md) and
[recovery checks](verification/scatter/README.md#recovery-model).
After a forced coordinator shutdown, reopening the same disk reused four
of six batches and reread 1,440 of 78,818 Parquet bytes on a small test pin.
This test assumes the original disk survives.

### Stream a pinned R2 snapshot

After [preparing the research VM and receipt](benchmarks/remote_stream/README.md),
point `PIN` at the trusted receipt for one immutable version of the table.
The private bucket uses the host's existing Wrangler login.

`--plan-only` fetches just the index pages and reports the Parquet
requests and bytes the query would use. Use `--plan-only --scan` to
estimate the unpruned alternative. Both modes block Parquet reads.
For CSV, run the indexed statement without either flag.

```sh
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=2085 GROUP BY 1 ORDER BY n DESC,1 LIMIT 10'
./zeroduck --r2-pin "$PIN" --plan-only -q "$sql"
./zeroduck --r2-pin "$PIN" --stats --groups-in-memory 8 -q "$sql"
```

The preview used 10 index reads and predicted all 38 Parquet requests
exactly. The second command allows only eight keys before spilling. On the
3.60 GB CELLxGENE snapshot it read **101.27 MB including the index**
and finished in 4.38 s. DuckDB took 5.04 s with the same selection
(medians of three runs each). Scanning all 1,439 groups took 148.78 s
and 157.04 s respectively (one run each). The index saved **97.2%**
of the transferred bytes for both engines. A common feature touched
every row group and saved no Parquet bytes. [Measurements and limits](benchmarks/results/remote_stream/README.md)
explain the shared range planner and the DuckDB staging control.

**What scales.** One query can stream more matches than fit in memory.
The reader fetches small directory pages, keeps at most two temporary
Parquet files and merges exact counts on disk before ranking. Three
separate R2 tests isolate different limits. Physical data stays at
GB scale.

* **Selective reads over a [1.009 PB logical table](benchmarks/results/remote_stream/README.md#a-logical-petabyte-with-80-mb-files).**
  Three 80.71 MB files repeat across 12.5 million positions. Both
  engines queried 64 neighboring or scattered matches with data reuse
  disabled. They fetched 368.92 MB of Parquet in either case. Index
  traffic grew from 178 KB to 9.72 MB when the matches were scattered.
  A [separate planning pass](benchmarks/results/remote_stream/README.md#cost-of-planning-every-group)
  visited all 175 million groups in 28 min 16 s at 32.8 MiB peak
  driver memory. It fetched only index pages and never ran SQL.
* **Every match through SQL.** The query driver held at 33.4 MiB from
  file 4,096 through 1,953,125 in a model that repeated 39 tiny files.
  The SQL reader and R2 proxy use additional memory outside that figure.
* **No repeated files.** ZeroDuck fetched 4,097 distinct R2 objects
  and returned 1,048,833 group counts with room for just 128 keys.
  The complete output matched DuckDB and an independent calculation.

**Scope.** One signed INT32 `feature_id` equality on the study schema,
with `COUNT(*)`, `SUM(value_count)`, both, or `COUNT(*)` grouped by
one integer column. The ZeroLang planner selects pages, masks and byte
ranges. A second ZeroLang executable evaluates SQL, spills and renders
rows. Python walks the directory, coordinates the bounded downloads
and hands verified groups to the guest. The default local executable is
unchanged. Each physical file must fit within 98 MB and 64 row groups.
The original compatibility publisher admits up to 4,096 physical files.
The streaming publisher below goes beyond that limit. The logical PB
tests build their own immutable directories. Transfer and disk
limits stop the query on exhaustion. Adjust cumulative allowances with
`--reads`, `--data-mib`, `--index-gets`, `--index-mib` and `--result-mib`.
Larger allowances permit more work while keeping the same queue sizes.

**Publish an Iceberg change.** The [streaming writer](benchmarks/remote_stream/README.md#publish-an-iceberg-change)
reads committed Iceberg manifests, tracks file locations on disk and
publishes new index pages only where needed. A reader keeps its old pin
until it finishes. On a local unpartitioned v2 table with 409,700
distinct two-row files, the next file took **83 ms** to publish and
wrote 12 index pages. A separate 3.60 GB CELLxGENE rewrite took
**42.65 s after commit**. The same selective query then read 78% more
Parquet bytes because the new row groups were larger.
[Publication lag and read costs](benchmarks/results/platforms/iceberg.md)
include 504 matched indexed reads on a private HTTPS mirror, with zero
writes from queries. The writer assumes one trusted checkpoint and
fixed schema. Row-level deletes and distributed pin publication remain open.

**Earlier update mode.** The [earlier Iceberg adapter](benchmarks/census/STUDY.md#read-a-pinned-version-with-sql)
compares committed snapshots,
reuses unchanged index pieces and verifies replacements before publishing
a new directory. While coverage lags, a reader excludes retired files
and scans every uncovered group, waits briefly for coverage, or reports a
limit. An existing reader can finish on its original snapshot.
`--r2-pin` reads only the exact version in its receipt. It includes any
groups marked mandatory in that version and never follows a moving latest pointer.

| Experiment | What changed |
| --- | --- |
| [MovieLens 32M, local](benchmarks/results/movielens/README.md) | For titles with 1–5 ratings, median ZeroDuck time went from 13.89 to 1.65 ms and DuckDB from 14.45 to 2.68 ms. Common titles still touched every file. |
| [CELLxGENE, private R2](benchmarks/results/census/README.md#when-the-index-is-late) | One selective lookup read 85.21 MB with current coverage versus 4,781.13 MB by scanning. Both engines received the same ranges. Most features were much more widespread. |
| [3.60 GB Iceberg rewrite](benchmarks/results/census/PROTOCOL.md#2-stage-during-compaction) | Building during compaction let two warm readers see the index within 3 seconds of commit on 29 of 30 repeats using verified files. The rewrite itself took minutes. |
| [Earlier directory](benchmarks/results/census/PROTOCOL.md#what-fits-at-781-million-files) | At 7.81 million synthetic file descriptions, the old 512-hit scattered query exceeded a 16 MB header budget. The [new paged reader](benchmarks/results/remote_stream/README.md) completed 512 and 2,048 scattered hits on a local model of the same size. |

**Limits.** The original update trials used two reader VMs on one Mac.
The streaming experiments use one VM. Delete-file
snapshots are unsupported. The [retirement model](verification/retirement/README.md)
found two ways a delayed removal could invalidate a newer index. Deletion
was simulated in memory only. Remote cleanup is disabled. The tests and
instruction proofs cover portions of the system. Full distributed
validation remains open.

Recheck the [published evidence](benchmarks/results/census/PROTOCOL.md)
with Python 3.12, without a bucket, a VM or the original dataset.

```sh
python3 benchmarks/census/protocol_audit.py --check benchmarks/results/census/protocol-checks.json
python3 benchmarks/census/progress.py --check
```

[How updates work](INDEX-PROTOCOL.md) · [Scale limits and costs](INDEX-SCALE.md) ·
[All four read paths](benchmarks/results/movielens/README.md) ·
[Network and update studies](benchmarks/README.md#gigabyte-scale-updates) ·
[Reproduce the TLA+ checks](verification/retirement/README.md#reproduce-the-pilot)

## Analytical SQL on an indexed table

The experimental `--analytics` reader can select several indexed keys,
check additional filters and project or aggregate many columns together.
In separate [matched tests](benchmarks/results/partitioned/README.md),
ZeroDuck, DuckDB and Iceblood returned the expected answers for 4,097
active fields, 32,720 `IN` members and 32,750 projected values. Indexed
ZeroDuck budgets 65,535 SQL bytes. Above 16 lookup keys it preserves the
whole filter and skips that posting shortcut. A broad list can read more
data. Wide results may need more local merge passes.
It supports DATE, fixed-point DECIMAL, casts, nested Boolean conditions
and conditional totals with CASE. The original **TPC-H Q1 and Q6**
matched on all 6,001,215 SF1 line items. On the same four-worker HTTPS
mirror, Q1 took 880 vs 1,056 ms and Q6 took 820 vs 978 ms using the
DuckDB CLI control. See the [matched trials and limits](benchmarks/results/analytics/lineitem.md).
Q1 and Q6 each read one table.

Index publication and query workers now read a [subset of V1 Zstandard
Parquet](engine/sql/analytics/README.md#compression-and-text-keys) alongside
Snappy and uncompressed files. The writer sets the codec. Reading an
object range fetches the stored bytes. For repeated text, each worker
can use small local IDs while counting, then send the name once per
group. The merger matches the actual names even if two files use opposite
dictionary orders. The [one-CPU text study](benchmarks/results/analytics/strings.md)
includes 32,771-group correctness checks, timing controls for less
repetitive text and the full cost of launching the analytical command.

Text `IN` now skips literals of the wrong byte length. In the
[one-CPU SF1 confirmation](benchmarks/results/analytics/strings.md#checking-text-membership),
Q12 took 475 ms, down from 490 ms in the first dictionary build.
DuckDB took 194 ms. A control that groups all shipments by order
priority took 386 ms for ZeroDuck and 399 ms for DuckDB.

For two local snapshots, add `--lookup-pin orders-v1.json`. The reader
matches one integer key and can group or filter on columns from either
table. Repeated keys produce every matching pair. NULL keys do not match.
The default build uses 64 MiB of row space and 4 MiB for bucket heads.
On overflow, split the build and repeat the probe under the same total
read budget. An explicit `--lookup-mib` requires the rows to fit in one
pass. [Try a local join](engine/sql/analytics/README.md#local-inner-join).

The [one-CPU study](benchmarks/results/analytics/local.md) verified
**3 of 22 complete TPC-H statements at SF1**. Q12 joined 1.5 million
orders to the line items in 543 ms for ZeroDuck and 289 ms for DuckDB.
The unfiltered join variant was close at 483 vs 482 ms. DuckDB also
led on local Q1 and Q6. Both programs had 512 MiB and read intact
local files. In the four-worker experiment above, the control staged
projected files and ran a DuckDB CLI per task. The timings describe
different execution paths.

Single-table queries run locally or on a fixed pool of Linux ARM64
workers. Joins run locally. The following commands build the three
ZeroLang programs and try queries on disposable data using the
[development environment](workspace/README.md).

```sh
bash engine/sql/analytics/build.sh
bash benchmarks/analytics/qualify.sh --example-dates
bash benchmarks/analytics/qualify.sh --example-join
bash benchmarks/analytics/qualify.sh --example \
  "SELECT region, product_category, SUM(revenue), AVG(quantity)
     FROM sales
    WHERE region IN ('US','UK') AND revenue > 100
    GROUP BY 1,2 HAVING SUM(revenue) > 100
    ORDER BY 3 DESC,1,2 LIMIT 10"
```

Workers recheck each row. The coordinator combines totals and counts
before computing an average, applying HAVING or choosing the top ten.
Temporary runs stay on local disk. The query sends results directly
and makes no object-store writes. Publishing a new immutable index
is a separate operation that copies the source files and writes pages.

See the [example with your own files and supported SQL](engine/sql/analytics/README.md),
[archived trials](benchmarks/results/analytics/README.md)
and [proof scope](verification/README.md#analytical-sql-on-pinned-columns).
This reader has its own ZQA1 pin. Large worker replies now stream in
complete batches up to 64 KiB. The CLI can stage CSV beyond 8 MiB on
local disk. Explicit limits and the shared scratch budget still apply.
The four-worker comparisons used a read-only HTTPS mirror on one host.
Live R2 and joins on this worker pool remain open.

See the [capacity register](benchmarks/analytics/CAPACITY.md) for the
local DuckDB and Iceblood checks. It separates automatic fallbacks,
explicit refusals and missing features by reader. For example, the
indexed path passed a single 512 MB file, 1,025 row groups per file
and 20,480 pages in a chunk in separate tests. Larger single rows now
stream through verified ranges of at most 8 MiB. A single selected row
must still fit the [73 MiB input and vector area](engine/sql/analytics/README.md#limits-and-failure-behavior).
New pins support counts and null tests on the outer LIST and STRUCT
values. The timings below predate this audit.

Four readers and one coordinator per engine each had one CPU and
256 MiB. On eight statements, the medians added up to **1.56 s for
ZeroDuck and 2.32 s for DuckDB 2.0.1**. Six synthetic sales queries
accounted for most of the time saved. The two CELLxGENE queries were
only 1.12× faster by summed medians. Both engines used the same range
planner. The control ran stock DuckDB CLIs with projected Parquet
files and CSV partial results.

## Which reader to use

**Use `bin/zeroduck -q 'SQL' FILE...` for local queries.** This is the
standalone Linux ARM64 executable and the default for new single-node
benchmarks. [Build it once](#local-files-on-linux-arm64).

**Use `./zeroduck --analytics` on a ZQA1 pin** for the
[analytical path](#analytical-sql-on-an-indexed-table). A second local pin enables one inner join.

**Use `./zeroduck --local-pin RECEIPT -q 'SQL'` for the local worker study.**
See [the scope and sample](#split-one-query-across-local-workers).
Use `--r2-pin` for the separate single-reader remote experiment.

**Use `./zeroduck --files-from LIST -q 'SQL'` for streaming.** This selects
the [separate serial reader](engine/sql/stream/README.md) regardless of
`ZERODUCK_SQL_READER`. It accepts one statement over `t`.

**Use `./zeroduck` for the prompt, GitHub samples or Docker.** For local
SQL the adapter builds and runs the same `bin/zeroduck` by default.
Select `ZERODUCK_SQL_READER=external` for the raw core control.
Prefix a command with `ZERODUCK_SQL_READER=adaptive` to run the previous
reader. Earlier versions include `sparse`, `text`, `shared`, `buffered`, `baseline` and `decoder`,
which shares just the five duplicate Zstandard regions. These [eight builds](engine/sql/README.md#implementation-and-checks)
have independent caches and accept the same SQL, local files and GitHub aliases.

```sh
./zeroduck -q 'SELECT count(*), sum(a.amount) FROM t a JOIN t b ON a.customer_id=b.customer_id'
ZERODUCK_SQL_READER=buffered ./zeroduck -q 'SELECT count(*), sum(a.amount) FROM t a JOIN t b ON a.customer_id=b.customer_id'
# Both print 4,199
ZERODUCK_SQL_READER=baseline ./zeroduck
```

**Use `./table` for the v47 positional interface.** On one Apple Silicon
Mac this reader reached 2.13× DuckDB 2.0.1 by summed median time and 2.70× by
geometric mean on 18 selected, individually repeated queries. For the same
queries run back to back its median speedup was 1.98×, falling to 1.71×
on 14 other queries. See the [local decision and validation](benchmarks/results/goal/README.md)
before choosing a reader. These commands run all three choices on the
bundled example from the repository root.

```sh
./table region starts_with :C amount @ examples/orders.parquet
ZEROLANG_READER=direct-index-next ./table region starts_with :C amount @ examples/orders.parquet
bash examples/session.sh
```

The first two commands both return `3,200,2,80,120,200/2`. The second
selects the [experimental CLI](experiments/direct-index-next.hex) with
direct group offsets, a smaller DISTINCT index and prefetch. It uses a
separate executable cache. The third demonstrates [multiple requests](#several-requests-in-one-process)
from a single trusted client. It reuses key storage and does not cache
answers. Linux ARM64 runs the executable directly. The examples use
Docker on macOS. The reported timings come from inside the running
Apple Linux VM, excluding container startup.

## Reading the dashboard

Open the dashboard directly and refresh to see new results. In the SQL
section, switch between the primary 18 and the other 14 for either
Shared or Buffered, or select the original SQL build. Choose a query
to see both directions and its SQL. Expand
**Compare shared and buffered readers in the same runs** for the
[regression checks](PROGRESS.html#compact).
Open **Compare read SQL support with DuckDB** for
working examples and current gaps. The historical panels use positional arguments. **Full
history** starts with v1. **By date** uses each build’s original save
time. Choose **Both engines · time (ms)** to compare median run times
and their middle 50% on a single query. The
[archive study](benchmarks/results/goal/history.md) explains which
queries work on older readers and why v6 is blank.

**See each pass** shows a separate test in which each engine runs
all 18 queries before switching. The median of these complete passes
measures the typical speedup for that workload. **Summed time** compares
totals built from each query's median time, so expensive queries have
more weight. **Geometric mean** gives the same weight to each query's
speedup. **v47 · Complete passes** pools the installed reader across
the three-engine repeats. Choose **Expanded 18** or **Other 14** in
that table to compare individual tests. The other 14 queries use
different columns from the final eight ClickBench shards. Select a
query in the detailed results for its own history.

[Both engines open](PROGRESS.html#connections) compares releasing pages
and retaining key storage in a long-lived process. [Final checks](PROGRESS.html#validation)
uses the same 14 other queries on two additional sets of files. Those
results are separate from reader selection and the main chart.

The engine is hand-authored AArch64 machine code. This includes file I/O,
metadata parsing, decoding, filtering, aggregation, memory management and
output. Use only directly authored hex or unchanged verified ZeroLang catalog
routines. No compiler, assembler, generated instructions or foreign runtime
in the query path. Test drivers, fixture writers and oracles live separately.

The [direct Parquet benchmark](benchmarks/results/goal/README.md) tracks
the 2× objective across 14 analytical queries, including all 100 original
ClickBench shards on the largest cases. A second panel adds full Q9,
Q11, Q14 and Q15 to the same 14 cases. It reports per-query results,
summed latency, profiles, correctness checks and the remaining gaps.

The [grouping study](benchmarks/results/rank/README.md) measures worker
imbalance, hash probes and ranking time on the full ClickBench input.
The [v32 string study](benchmarks/results/arm-scan/README.md) covers the
new Snappy byte-array loop and full-result verification against DuckDB.
Run `bash benchmarks/vm/apple.sh` to benchmark Q37 and Q38 on all 100
original ClickBench shards in the [persistent Apple VM](benchmarks/vm/README.md).
See [the DuckDB performance investigation](benchmarks/results/vm/README.md)
for the stock results and independent decoder experiment.

[Apple Container and Docker benchmarks](benchmarks/results/runtimes/README.md) compare
host-mounted files and Linux-local storage for both engines.
[Footer compatibility](benchmarks/results/writers/README.md) and
[Snappy and string lookup costs](benchmarks/results/decode/README.md) cover the current reader.
[Filtered string grouping, worker profiles and benchmarks](benchmarks/results/filtered-groups/README.md) cover v30.
[Predicate chains and full ClickBench Q37/Q38 results](benchmarks/results/predicates/README.md) cover v29.
[Exact two-pass ranking, narrow integers and page-view baselines](benchmarks/results/buckets/README.md) cover v28.
[Floating-point filters, Q14 profiling, Q15 composite keys and Q34 URLs](benchmarks/results/numeric/README.md) cover v27.
[DOUBLE, paired groups and grouped distinct rescans](benchmarks/results/double/README.md) cover v26.
[Shared scans, fractional filters and sparse selections](benchmarks/results/measures/README.md) cover v25.
[Distinct profiling and partitioned counts](benchmarks/results/probes/README.md) cover the previous reader.
[Exact distinct, counters and long IN lists](benchmarks/results/distinct/README.md) cover the earlier implementation.
[High-cardinality Q13 results](benchmarks/results/phrases/README.md) cover the earlier single-pass reader.
[Earlier ClickBench query coverage and results](benchmarks/results/click-reads/README.md)
cover frequency ranking, string keys and filtered counts.
[Independent grouping and two-column filters](benchmarks/results/columns/README.md)
cover the previous reader and matched DuckDB comparisons.
[Fixed-size string benchmarks](benchmarks/results/string-next/README.md) cover the earlier reader,
Snappy copy loops and projected Parquet.
[String filtering and storage results](benchmarks/results/strings/README.md)
cover the previous Linux reader, URL profiles and DuckDB native storage.
[V14 single-table results](benchmarks/results/prejoin/README.md) cover native
Apple Silicon, Linux ARM64, TPC-H projections and Apache compatibility.

## Filtered inner join

For SQL use [`./zeroduck --dimension`](#join-two-parquet-tables). The
following commands use the separate positional interface.

Use `./join [--by ATTRIBUTE] DIM DKEY DOP DVALUE FKEY FOP FVALUE MEASURE MODE FACT...`.
The first path is a single dimension Parquet file. Each key has its own
[integer predicate](#query-one-sharded-table). The measure comes from
the fact files. For example, this self-join uses two copies of the fact
file to make the duplicate and NULL handling visible.

```sh
./join examples/orders.parquet customer_id nn 0 customer_id ge 1000 amount '+#' \
  examples/orders.parquet examples/orders.parquet
# 6,200,4,-20,120,200/4
```

The result is one CSV row with COUNT(*), SUM, COUNT(measure), MIN, MAX
and exact AVG as an unreduced fraction. NULL keys never match, even
under IS NULL. Duplicate keys on either side contribute all matching
pairs. A matched row with a NULL measure contributes only to COUNT(*).
With no matches the output is `0,NULL,0,NULL,NULL,NULL`.

Choose `'#'` for serial execution, `'+#'` for parallel fact files or
`'^#'` for shared row groups across uneven files. These modes use grouped
state internally. Without `--by` they return one aggregate row. The build scan is
serial. Workers inherit the dimension hash table and use private fact
groups. Each worker returns one aggregate or one partial result per output
attribute. The limit is 131,072 distinct non-NULL dimension keys after
filtering. Unmatched fact keys do not allocate groups. The reader rejects
overflow of the unsigned 64-bit joined row count and uses a signed
128-bit sum. The same trusted-input restrictions as `./table` apply.
The join supports equality on signed integer keys and returns aggregates only.

Run `benchmarks/join.sh` for validation. See the [join report](benchmarks/results/join/README.md)
for DuckDB comparisons and the [memory map](engine/MEMORY.md) for layout.

### Group by a dimension attribute

Add `--by ATTRIBUTE` before the dimension path. The attribute is a signed
INT32 or INT64 column from that file. The join keys and fact measure are
independent of it. This example groups by the dimension's amount and
sums the fact's amount, using two copies of the fact file.

```sh
./join --by amount examples/orders.parquet customer_id nn 0 \
  customer_id ge 1000 amount '+#' examples/orders.parquet examples/orders.parquet
# -20,2,-40,2,-20,-20,-40/2
# 120,2,240,2,120,120,240/2
# NULL,2,NULL,0,NULL,NULL,NULL
```

Each output row starts with the attribute followed by the six aggregates.
Groups sort ascending with NULL last. With no matches there are no rows.
Duplicate dimension keys with different attributes contribute to each
corresponding group. Repeated identical attributes also retain multiplicity.
All three execution modes work. In grouped mode the build side permits up
to 1,048,576 selected rows with non-NULL keys and up to 131,072 distinct
non-NULL output attributes. An exceeded limit returns status 2.

[Large-dimension benchmarks](benchmarks/results/join-scale/README.md)
compare one and eight workers and ordered, random, hot and missing keys.
The [worker reduction study](benchmarks/results/reduce/README.md) compares
the previous reader with its predecessor and DuckDB across output sizes.
The [build and probe study](benchmarks/results/probe/README.md) covers the
compact dimension hash and Linux page preparation. The current reader
[checks the fact predicate before preparing memory](benchmarks/results/selective/README.md).
When fewer than 16,384 keys could match according to its upper bound,
the worker leaves its 16 MiB hash demand-paged.

## Query one sharded table

Run from this directory. The examples repeat a small shard to make the
cross-file result easy to verify. In practice pass a shell glob such as
`data/orders/*.parquet`. Every path contributes once, including duplicates.

```sh
./table customer_id ge 1000 amount + examples/orders.parquet examples/orders.parquet
# 6,200,4

./table customer_id ge '1000&lt1200' amount @ examples/orders.parquet
# 2,120,1,120,120,120/1

./table customer_id nn '0|nu0' amount '+#' examples/orders.parquet
# 999,1,99,1,99,99,99/1
# 1000,1,120,1,120,120,120/1
# 1050,1,NULL,0,NULL,NULL,NULL
# 1200,1,-20,1,-20,-20,-20/1
# NULL,1,80,1,80,80,80/1

./table region eq :CA amount @ examples/orders.parquet
# 3,200,2,80,120,200/2

./table region starts_with :C amount @ examples/orders.parquet
./table region in ':CA,US' amount @ examples/orders.parquet
./table region contains :A amount @ examples/orders.parquet

./table --sql 'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000' examples/orders.parquet
# 3,100
```

Use `./table [--also MEASURE2] [--by KEY] [--and COL OP VALUE | --or COL OP VALUE]... FILTER OP VALUE MEASURE [MODE] FILE...`.
The executable accepts
the same positional arguments. It opens files, checks the flat schema across
shards and workers, projects columns and produces CSV. The launcher packs
and mounts files for Docker on macOS. SQL argv includes a reserved empty
argument and the optional dimension path. Docker startup and individual bind mounts
can dominate small reads. Use an already running Linux ARM64 environment
for interactive timing. The benchmark scripts run inside that environment.

| Mode | Result |
|---|---|
| omitted, `+` or `^` | COUNT(*), SUM(measure), COUNT(measure) |
| `@`, `+@` or `^@` | Same three, followed by MIN, MAX and AVG |
| `'#'`, `'+#'` or `'^#'` | Selected group key, then the six extended aggregates, sorted ascending with NULL last |
| `'#10'`, `'+#10'`, `'^#10'` | First ten groups after merging and sorting. Positive limit up to 131072 |

Use `+` for ordinary sharded reads. For uneven files with many row groups,
try `^` to share row groups across the entire file list. Each of eight workers
walks every footer, so this can slow down balanced inputs. Floating-point reductions can vary slightly with worker order. For example, `./table customer_id ge 1000 amount
'^#' examples/orders.parquet examples/orders.parquet` groups two inputs.

The plus prefix uses eight Linux workers. With fewer than eight files,
workers share row groups. Otherwise each takes a file from a shared
queue, reserves its first group, then publishes the remaining groups.
After the queue empties, workers can help with unfinished files.
With fewer than eight groups, some workers only process metadata.
Eligible grouped counts share address translations. Each worker has
private stacks, predicate records and decode scratch. The reader can
fall back to separate address spaces. See [worker ownership](engine/MEMORY.md#scan-frame-and-parallel-ownership).
Keep inputs unchanged throughout the scan. The parent waits for every
worker before emitting results. The compact output uses checked signed
64-bit sums. Extended and grouped integer and DECIMAL reads use signed 128-bit sums.
An empty sum, minimum, maximum or average prints NULL. The exact average
is deliberately unreduced. General grouping supports 131072 distinct non-null
integer or byte keys plus NULL. Byte-key COUNT(*) can exceed this bound. By default the group key is the integer filter column.

### Several requests in one process

Run `bash examples/session.sh` to try the experimental
[session reader](experiments/channel-idle.hex). The [example](examples/session.sh)
sends four requests using the five rows in [orders.parquet](examples/orders.parquet).
The first and last use the same integer filter. In between, one query
selects regions beginning with C and one counts distinct customer IDs by
region. Both CA and US have two distinct IDs. Their order can vary.
The shell frames the arguments. The ZeroLang executable reads the files
and computes every answer anew. On macOS the example starts one Docker
container for the entire sequence.

For an existing Linux ARM64 process, [the frame writer](benchmarks/vm/channel_client.sh)
uses `LC_ALL=C` and sends an eight-digit ASCII byte length followed by
NUL-terminated arguments, including the last path. Each reply ends with
a line containing just `.`. Wait for that line before accepting an answer.
An incomplete reply must be discarded. Close stdin between requests to
end the session. A malformed request or query failure ends the process.
Use one trusted client and trusted files. Retained memory can contain
bytes from earlier queries. See the [limits and cleanup rules](engine/MEMORY.md#experimental-mixed-requests).
The single-query `./table` command and the benchmark for running a list
of queries in one process have separate timing results.

### Two measures with a shared filter

```sh
./table --also customer_id region eq :CA amount @ examples/orders.parquet
# 3,200,2,80,120,200/2,2050,2,1000,1050,2050/2
./table --also quantity --and tax lt 0.03 discount ge '0.05&le0.07' price '+@' .build/real/measure-decimal/*.parquet
```

Pass `--also` first. Both measures use the same selection and independent
NULL counts. A scalar result starts with COUNT(*), followed by SUM, COUNT,
MIN, MAX and AVG for the positional measure and the same five fields for
the additional measure. An all-NULL measure produces `NULL,0,NULL,NULL,NULL`.
An empty scalar selection still returns one row. Use `@`, `+@` or `^@`.
For grouped reads, add `--by KEY` after `--also MEASURE2` and use a `#`
mode. Each output row starts with its group key, followed by the same
eleven fields. An empty selection returns no groups. Integer and byte
keys work. Repeated measures work. Compact output, distinct and SQL
exclude `--also`.

### FLOAT and DOUBLE measures

```sh
./table payment_type eq 1 fare_amount +@ .build/real/yellow/0[1-8].parquet
./table --also tip_amount --by PULocationID payment_type eq 1 fare_amount '+#' .build/real/yellow/0[1-8].parquet
```

Use a Parquet FLOAT or DOUBLE as either measure in extended or grouped
output. FLOAT values widen to binary64 before aggregation. Both may be
paired with another floating-point value, a signed integer or a supported
DECIMAL. Floating-point group keys, distinct values and compact measures
remain unsupported. The [join path](#join-two-parquet-tables) uses signed
integer keys, attributes and measures.

SUM uses a compensated binary64 accumulator. AVG divides the compensated
sum by the number of defined values and prints a floating-point number.
Integer and DECIMAL averages keep their exact fractions. Finite output
uses up to 18 significant digits, sometimes with a base-ten exponent.
An input NaN counts as defined and sorts above other values for extrema.
Special results print as `NaN`, `inf` and `-inf`. Intermediate overflow can
produce infinity, and combining opposite infinities produces NaN.
Cancellation, overflow and reduction order can affect results. The taxi
tests compare exact keys, counts and parsed extrema and allow an error of
`1e-10 * (1 + abs(reference))` for finite sums and means. That tolerance
is a validation criterion for this dataset. For exact money totals use
a supported DECIMAL or integer cents.

### Floating-point filters

```sh
./table trip_distance ge 5.25 fare_amount +@ .build/real/yellow/0[1-8].parquet
./table --and fare_amount lt 30.75 trip_distance ge 5.25 tip_amount +@ .build/real/yellow/0[1-8].parquet
./table --by PULocationID trip_distance ge '5.25&lt12.5' fare_amount '+#' .build/real/yellow/0[1-8].parquet
```

Each predicate may use FLOAT or DOUBLE. Numeric comparisons, ranges,
IN lists and `nu 0` or `nn 0` work. For grouped reads, name a separate
integer or byte key. A simple filter can aggregate its own column directly.
Use lowercase `inf`, `-inf` and `nan`. The two zeros compare equal. All
NaNs compare equal to each other and above positive infinity. NULL
remains a missing value.

Use ordinary signed decimal notation, with digits on both sides of a
decimal point when present. Scientific notation is unsupported on input.
Whole numbers must fit signed INT64. A fractional literal permits at
most 18 places and an absolute coefficient up to 2^53 after removing
the decimal point. Division uses binary64. FLOAT thresholds round to
binary32 before comparison. Use DECIMAL for exact decimal comparisons.

### Counts and byte keys

Use a quoted `'*'` in the measure position for COUNT(*) alone. This skips
the measure scan. Grouped counts emit key and count in descending frequency
order. To use a byte key, always name it with `--by`. Byte keys also sort by
frequency with a named numeric measure. Integer grouping with a named measure
retains key order. Ties in frequency have no guaranteed order.

```sh
./table URL contains :google '*' +@ .build/real/hits/[0-7].parquet
./table --by MobilePhoneModel MobilePhoneModel ne : '*' '+#10' .build/real/hits/[0-7].parquet
./table --by SearchPhrase SearchPhrase ne : '*' '^#10' .build/real/hits/[0-7].parquet
./table --by region customer_id ge 1 amount '+#2' examples/orders.parquet
```

Binary keys use `0x` followed by uppercase hex so arbitrary bytes are safe
in CSV. Empty is `0x`, NULL is `NULL`, and `0x4341` means CA. A key can be
at most 1 MiB. Explicit grouping reserves 1,284 MiB of shared virtual memory.
Byte-key COUNT(*) uses a shared frequency table. On large pages workers
combine repeated counts locally before updating the shared table.
Key records occupy the larger of 32 bytes and the eight-byte-aligned
size of a 20-byte header plus the key. When the last AND
condition filters the grouping key, the reader filters and counts in one
key pass. All-present PLAIN pages can skip hashing rejected rows.
Dictionary entries, nullable pages and concurrent reservations can still
consume space for unselected keys. Capacity depends on key sizes, padding
and available table slots. Byte grouping with a named numeric measure
retains the general group limit. Exhaustion returns status 2. These positional commands have no
disk spill. The [direct SQL path](engine/sql/external/README.md) can spill byte groups. LIMIT up to 64 reduces ranking work.
All groups must still fit.
Larger limits and unlimited frequency output require a full sort and
can hold at most 16,777,216 result pointers, including a NULL group.
The smaller top-K path can rank more groups if records fit.
When all workers share an address space, the reader can reserve one
additional anonymous virtual arena.
See the [memory map](engine/MEMORY.md#shared-byte-grouping) and
[eight-shard ClickBench Q13 results](benchmarks/results/phrases/README.md).

### Exact COUNT(DISTINCT)

Use `%` as the measure to count distinct non-NULL values of the
filter column. Use one comparison. For all values use `nn 0` on integers
or an empty prefix on bytes. Empty strings and integer zero count.
For grouped distinct use a signed integer measure with `#d` and an optional
positive limit. Results are key and cardinality, highest first. A selected
group with only NULL measures returns zero.

```sh
./table UserID nn 0 '%' +@ .build/real/hits/*.parquet
./table SearchPhrase starts_with : '%' +@ .build/real/hits/*.parquet
./table RegionID nn 0 UserID '+#d10' .build/real/hits/[0-7].parquet
./table --by MobilePhoneModel MobilePhoneModel ne : UserID '+#d10' .build/real/hits/[0-7].parquet
./table --by SearchPhrase SearchPhrase ne : UserID '^#d10' .build/real/hits/[0-7].parquet
```

These are positional queries. Scalar distinct cannot be combined with
`--by`, a second filter or a compound integer expression. Grouped distinct
counts each (key, measure) once across all files. The single byte filter
on the group key can exceed the ordinary 131,072-group limit. Each
distinct set reserves 1 GiB of virtual memory. Parallel single-pass
grouped distinct can also reserve 520 MiB for exact partitioning.
An unavailable mapping falls back to the shared table. Exhausting record
space or the integer probe bound returns status 2. This positional interface has no spill path.
Use [direct SQL](engine/sql/external/README.md) for automatic spill on eligible counts.
See [limits and ownership](engine/MEMORY.md#exact-distinct) and the
[DuckDB comparisons](benchmarks/results/distinct/README.md).

### Composite frequency ranking

```sh
./table --by SearchPhrase SearchPhrase ne : SearchEngineID '+#c10' .build/real/hits/*.parquet
```

Use `#cK`, `+#cK` or `^#cK` with K from 1 to 64. Supply a single
byte predicate on the explicit byte key. The measure argument names
the second key, a signed integer. Each output row contains that integer,
the hex-encoded byte key and COUNT(*), in descending frequency order.
A NULL integer forms its own group. Every matching row contributes,
including duplicates across files. Ties are unordered. This positional query must
fit the byte arena and the exact pair table even for a small K. One
integer can live in the byte record itself, with additional values and
NULLs in the pair table. See the [memory layout](engine/MEMORY.md#grouped-distinct-and-composite-keys).

### Adaptive top-K byte counts

```sh
./table --by URL URL starts_with : '*a' '+#10' .build/real/hits/*.parquet
```

Use the reserved measure `*a` to rank 1–64 byte keys when the set of
distinct keys may exceed memory and some keys occur frequently. It
requires one byte predicate on the explicit grouping key. The example
includes empty strings and excludes NULLs. Use `ne :` to exclude empty
strings too. Keep the files unchanged for the whole query.

The first scan counts hash buckets in 32 MiB. The second counts exact
keys in the busiest buckets. A skipped key cannot have more occurrences
than its entire bucket. The reader checks this bound against the Kth
count before returning any rows. A failed check or candidate space
exhaustion triggers eight regular partitions, for up to ten scans total.
The final counts are exact. Ties have no secondary order. Each fallback
partition must fit. The ordinary `*` form still does one scan and is a
better starting point for small sets.

### Partitioned counts

For a set that exceeds the single-pass capacity, use `%2`, `%4` or `%8`
to split a scalar distinct count across that many scans. For the top
1–64 byte keys by frequency, use `*2`, `*4` or `*8` with `--by` and
one byte predicate on that same key. These six measure names are reserved.

```sh
./table SearchPhrase starts_with : '%2' +@ .build/real/hits/*.parquet
./table --by SearchPhrase SearchPhrase ne : '*2' '+#10' .build/real/hits/*.parquet
./table --by URL URL starts_with : '*8' '+#10' .build/real/hits/*.parquet
```

For exact distinct counts per byte key, use a signed integer measure and
`#dP:K`. P is 2, 4 or 8 and K is 1–64. The sole predicate must use the
explicit byte grouping key. For example, this ranks search phrases by
distinct users over two scans.

```sh
./table --by SearchPhrase SearchPhrase ne : UserID '+#d2:10' .build/real/hits/*.parquet
```

Each pass reads the same files and owns a disjoint subset of values.
Keep all files unchanged throughout the query. The reader releases the
pass's set before starting the next one, then sums cardinalities or ranks
the local winners together. Equal counts can return in any order.
There are no temporary files. Every partition must still fit, so skewed
keys can exhaust the set even with eight passes. An unsuccessful pass
fails the query without publishing the partial result. Use the ordinary
`%` and `*` forms for one scan. For grouped distinct, `#d10` still means one scan and ten results.

### Fixed-point decimals

The table reader supports DuckDB-style DECIMAL annotations on INT32
(precision up to 9) and INT64 (up to 18) for both measures and both
filters. Enter cutoffs in logical units. For example
`./table q ge 25 price @ lineitem.parquet` compares a DECIMAL(15,2) q
against 25.00. SUM, MIN and MAX retain trailing zeros. AVG remains an
exact fraction with a fixed-point numerator and non-NULL row denominator.
Use `ge '-0.25&lt1.5'` for a half-open interval or `in '0.01,0.2,1'`
for membership. Each literal needs digits before and after any decimal
point. Excess fractional places are rejected, including trailing zeros.
The engine also rejects exponents, scaled signed 64-bit overflow and
fractional literals on non-decimal columns.
Decimal grouping keys, other writer annotations and fixed-length byte
decimals remain open.
The primary decimal predicate supports explicit grouping by another key.
The reader expects trusted files that respect the declared precision.

### Independent grouping and predicate chains

```sh
./table --by customer_id --and amount ge 0 region starts_with :C amount '#' examples/orders.parquet
# 1000,1,120,1,120,120,120/1
# NULL,1,80,1,80,80,80/1

./table --or region eq :CA amount lt 0 amount @ examples/orders.parquet
# 4,180,3,-20,120,180/3
```

For grouped output with multiple predicates, specify `--by KEY` before
the filters. The positional predicate runs first. Then the reader applies
each `--and` or `--or` in the order written, left to right. For example,
`--or y eq 7 --and s eq :red k ge 0` means `(k >= 0 OR y = 7) AND s = 'red'`.
There is no implicit AND precedence or nested expression syntax. A comparison
with NULL does not select a row. A later OR can select it. Use `nu` and
`nn` for explicit numeric NULL tests.

Repeat the flags as needed within argv and memory limits. Each clause
uses one column and accepts the existing numeric or byte expressions.
Multiple clauses can name the same column. The per-expression limit of
16 numeric terms still applies. The order affects work performed, so put
a selective cheap filter in the positional slot. These options apply to
the positional table reader. The SQL frontend, joins and specialized
distinct and partition modes retain their own restrictions.

#### ClickBench page views

Run Q37 with `URL` and Q38 with `Title`. The day range covers July 2013
in the original Parquet files. The empty byte literal is `:`.

```sh
for key in URL Title; do
  ./table --by "$key" --and EventDate ge '15887&lt15918' \
    --and DontCountHits eq 0 --and IsRefresh eq 0 --and "$key" ne : \
    CounterID eq 62 '*' '+#10' .build/real/hits/*.parquet
done
```

Use `bash benchmarks/predicates.sh timings` for the [DuckDB comparison](benchmarks/results/predicates/README.md).
It compares all groups as well as the ten highest counts.

### Predicates

- Integer comparisons use `eq ne lt le gt ge`. Cutoffs are signed decimal.
  Converted INT32 DATE uses signed days since 1970-01-01. INT64
  TIMESTAMP_MICROS uses signed epoch microseconds. For example,
  `l_shipdate ge '9131&lt9496'` selects 1995, excluding 1996-01-01.
  Neither temporal type can serve as a numeric measure. A UINT16 day
  number is an ordinary integer. For example, use
  `--and EventDate ge '15887&lt15918' CounterID eq 62` for July 2013 in
  the ClickBench Parquet files.
- Signed integer min/max statistics can rule out a row group for
  multiple comparisons on a column, including a range or IN list.
  A pure AND chain can reject a group using any eligible filter column.
  For a repeated column the reader uses one clause for this check.
  Any `--or` disables this independent rejection.
- Use `in '1,3,5'`, `nu 0` for IS NULL or `nn 0` for IS NOT NULL.
  Combine up to 16 terms on one column with `&` and `|`, evaluated from
  left to right. For example `ge '10&lt20|eq42'` means (10 ≤ x < 20) OR x = 42.
  Quote the expression to protect it from the shell.
- For a flat BYTE_ARRAY filter, prefix the literal once with a colon.
  The positional reader accepts `eq`, `ne`, `lt`, `le`, `gt`, `ge`,
  `starts_with`, `contains` and `in`. Use `starts_with ':https://'`,
  `contains ':news'` or `in ':red,blue,green'`. Matches are case-sensitive
  bytes, with no normalization or wildcards. An empty prefix or substring
  (`:`) matches every non-NULL value. Empty IN members match the empty
  string. Commas separate IN members, with no escaping or trimming.
  Embedded NULs in argv are unsupported. For two or more members each
  worker builds a [private index](engine/MEMORY.md#string-membership)
  per active IN predicate. It uses 64 KiB plus eight bytes and 24 bytes
  per member. Each candidate still requires exact equality.
  A standalone COUNT(*) using a comparison or prefix can resolve some
  Snappy V1 PLAIN pages directly from the page statistics. This requires
  trusted byte ordering, usable bounds and an explicit null count.
  See [the checked conditions](engine/MEMORY.md#byte-page-bounds).
  A possible match always gets a full byte comparison. Use one byte comparison per
  clause. String joins remain outside this interface.
- The [SQL interface](engine/sql/README.md) uses SQL literals, name
  binding and precedence checks. Use `FROM t` to refer to your input files.

**Trusted data only.** Tested with DuckDB 2.0.1 and PyArrow 26.0.1, flat
schemas tested from 1 through 16,384 fields, required and optional signed INT32/INT64,
including signed and unsigned 8- and 16-bit annotations stored in INT32, FLOAT, DOUBLE,
V1 and V2, PLAIN, PLAIN_DICTIONARY, RLE_DICTIONARY and dictionary fallback.
V14 handles numeric field IDs immediately after the name, per-column
key/value metadata before the data offset, and empty V1/V2 data pages
with both lengths zero. On pages it visits, the current reader checks a
present PageHeader CRC over the stored payload before decompression.
Checksummed pages require the ARM CRC32 instructions. Pruned chunks may
remain unchecked. A fully masked Snappy V1 page or a scalar count
settled by trusted byte statistics can skip decompression
after header, CRC and length-prefix checks. Malformed commands or IDs
inside skipped bodies may go undetected. This is separate from the Zstandard
frame checksum. Supported codecs are uncompressed, Snappy and a subset of Zstandard.
The native Zstandard decoder handles ordinary frames with raw, RLE and
compressed blocks, including Huffman literals and FSE sequences. It reserves
256 KiB of stack workspace and allows up to 128 KiB of literals per block.
Dictionary IDs, checksummed frames and skippable frames are unsupported.
Parquet dictionary encoding is independent of Zstandard dictionary IDs.
Column descriptors are allocated from the footer count. There is no
fixed engine limit on the number of flat fields. The file format, available
memory and supported schema encodings still constrain input size.
Shards may reorder flat columns or change the root label. The reader checks
each leaf definition against the first file, including unselected columns.
Use unique column names. The table reader normalizes reordered Compact
Protocol fields and explicit tags in supported footers, including schema,
row-group, chunk and statistics structs. This does not reorder page headers.
The normalization path accepts positive field IDs through 31, sorted gaps
up to 15 and nesting up to 16. A changed Parquet field ID, annotation,
physical type, optionality or other leaf content can still cause rejection.
The parser supports a subset of logical annotations and metadata types. It trusts
writer statistics for pruning and skips unused payloads. There is no general
validation guarantee for malformed input. Nested schemas, external dictionaries,
and arbitrary SQL are outside this contract. Row groups and decoded blocks
retain the limits below. The new reader reserves 656 MiB of virtual scratch
per worker and uses additional shared storage in parallel modes. See measured
resident usage in [the benchmark report](benchmarks/README.md).

The [native Apple Silicon study](benchmarks/results/native/README.md)
compares v13, direct dictionary filtering and DuckDB. The Mac test host
runs trusted, hash-checked images on fixed public files in child processes.
Process isolation alone does not protect files or limit every resource.

The [cache and CPU placement study](benchmarks/results/cache/README.md)
compares the default unpinned reader with experimental batch and affinity
builds. Run `benchmarks/cache.sh` after both public suites on Linux ARM64
with guest CPUs 0–7 available to Docker.

Run `tests/layout.sh` to check the [Zstandard memory map](engine/MEMORY.md)
against the packed executable and the archived overlapping layout.
`benchmarks/table.sh` runs this check before regression tests.
See [public dataset results](benchmarks/README.md) or run `benchmarks/public.sh`.
Run `benchmarks/public.sh full` for the full ClickBench shard set. This
downloads the original 100 files on first use. The two queries are custom.
Run `benchmarks/public.sh varied` for alternate predicates and projections.
Use `benchmarks/profile.sh` after fetching NYC files to compare CPU profiles.
Use `benchmarks/profile.sh varied` for the v10/v12 cross-dataset comparison.
Use `benchmarks/scaling.sh` for interleaved comparisons and the skew test.
Reproduce synthetic timings with
`benchmarks/table.sh parallel`, `benchmarks/table.sh codecs` or
`benchmarks/table.sh current`.
The [milestone log](PLAN.md) records coverage gaps. The earlier entry
points below remain available for comparison.

## Earlier single-file filtered aggregate

```sh
./query examples/orders.parquet customer_id ge 1000 amount   # 3,100,2
./query examples/orders.parquet amount lt 100 customer_id    # 3,2199,2
./query sample.parquet amount ge 50 amount                  # 2,131,2
```

Use `./query FILE FILTER_COLUMN OP INTEGER SUM_COLUMN`. Choose `eq`, `ne`,
`lt`, `le`, `gt` or `ge`. Names are case-sensitive. Quote names containing
spaces. The cutoff is a signed 64-bit decimal integer with an optional minus.
The first example is equivalent to

```sql
SELECT count(*), sum(amount), count(amount)
FROM 'examples/orders.parquet' WHERE customer_id >= 1000;
```

The [five example rows](examples/orders.sql) include three matching customers.
Their amounts are 120, NULL and -20. The CSV therefore reports three matches,
a sum of 100 and two non-null amounts. A null filter value never matches.
A sum with no contributing values prints `NULL`, including `0,NULL,0` for
no matches. The same column can serve both roles.

[query](query) packs [engine/query.hex](engine/query.hex) on demand with the
local Zero tool (setup below). It launches the ELF directly on Linux ARM64
or uses Docker on this Mac. Docker needs read access to the file and execute
access to the binary as UID 65534. On Linux ARM64 the packed equivalent is
`.build/query customer_id ge 1000 amount < examples/orders.parquet`.
Supply seekable input. All argument parsing, matching, decoding and CSV
formatting run in the ELF. A rejected query exits 2.

**Input contract.** Use trusted flat DuckDB 2.0.1 Parquet files with the
tested V1 metadata layout, 1–13 columns, uncompressed or Snappy pages,
PLAIN or PLAIN_DICTIONARY, and required or optional signed INT32 or INT64
for both selected columns. The reader binds names in either order, parses
chunk metadata and skips unrelated payloads, including tested text and
double columns. It reads the filter first and aligns the sum by logical row.
Selecting one column twice currently scans it twice. Other writers, arbitrary
metadata layouts and malformed files may fail or give incorrect answers.
The standalone binary has no whole-program verification.

One comparison and the three output aggregates are supported. Intermediate
signed 64-bit sum overflow rejects the query. The row-group limit is
16,777,216 rows. The reader maps the file and reserves 416 MiB of virtual
scratch, including two 128 MiB Snappy buffers for dictionary and data.
Resident memory is unmeasured.

Run `benchmarks/query.sh` for the differential suite or
`benchmarks/query.sh --benchmark` for tests followed by timing.
See [results and methodology](benchmarks/README.md) and [PLAN.md](PLAN.md).
The sections below describe earlier fixed-query binaries.

## Two-column orders scan

[engine/orders.hex](engine/orders.hex) is a second standalone Linux ARM64
program for this fixed query.

```sql
SELECT COUNT(*), SUM(amount) FROM 'orders.parquet' WHERE customer_id >= 1000;
```

```sh
# Rebuild and run the differential suite and benchmarks on Docker ARM64
LAYOUT=orders benchmarks/run.sh
# Same values with ~10% missing customer IDs and ~20% missing amounts
LAYOUT=orders_nullable benchmarks/run.sh
# Identical values written with and without amount dictionaries
LAYOUT=dictionary benchmarks/run.sh
python3 benchmarks/dictionary_summary.py
# Paired four-layout comparison of original, scalar, and ARM NEON readers
LAYOUT=matrix benchmarks/run.sh
# Summarize the archived matrix
python3 benchmarks/matrix_summary.py
# Direct execution on Linux ARM64
set -o pipefail
.build/orders < orders.parquet | od -An -t d8 -w24
```

The three little-endian 64-bit words are COUNT(*), the signed sum and
COUNT(amount). A zero third word means the SQL sum is NULL. This matters
when all matching amounts are absent. Exit 2 means rejection, including
signed 64-bit intermediate overflow. Use a seekable file.

The schema must contain exactly two nullable BIGINT columns in the order
`customer_id`, `amount`. Use DuckDB 2.0.1 uncompressed V1 pages
and the supported metadata order. Each chunk can use PLAIN or
PLAIN_DICTIONARY. The latter requires a PLAIN INT64 dictionary and 1–24 bit
IDs. RLE and bit-packed runs can coexist. Only present values consume IDs.
The reader checks the dictionary size against the first data offset and
rejects IDs outside the dictionary. It accounts for trailing Bloom filters
without querying them. A later group can switch back to PLAIN. Switching
encodings within a chunk, RLE_DICTIONARY, reversed columns and groups over
16,777,216 rows remain unsupported.

The reader reserves 160 MiB of virtual scratch space plus the mapped file.
Up to 128 MiB holds one decoded page of INT64 values, used only for dictionary
pages. This reservation is not a measurement of resident memory. For each group,
it writes one selection byte per logical row, then consumes those bytes while
scanning amount pages. A second scratch region holds page validity. A single
all-present run avoids filling that region. Mixed pages use ARM NEON to
expand each complete byte of packed definition levels into eight validity
bytes and count present rows. Short tails use scalar code. The nullable
loops advance by eight bytes per present value. Absent rows reuse an
in-bounds word immediately before the cursor and mask it out. The validated
page header precedes even an empty value stream. Both chunks are scanned, with
no group pruning in this variant. This is a specialized reader for trusted
inputs, not a general SQL interface.

## Single-column filtered scan

[engine/scan.hex](engine/scan.hex) is a standalone Linux ARM64 executable
in hex. It computes `COUNT(*), SUM(n) WHERE n >= 0` on the sole column of a
supported file. It accepts variable-size pages, uneven groups and nullable
INT64 values. The column name can vary. There is no SQL parser yet.

```sh
mkdir -p .build
.tools/zero pack --file engine/scan.hex --out .build/scan --executable
# On Linux ARM64, supply a regular file, not a pipe
.build/scan < input.parquet | od -An -t d8
```

The two signed words are the count and sum. Treat a zero count as SQL NULL
for the sum. Check exit status before consuming output (use pipefail for the
pipeline). Exit 2 indicates rejected input, overflow or an I/O error.

**Input contract** — DuckDB 2.0.1 files with one optional BIGINT, uncompressed
V1 PLAIN pages, the supported schema prefix and DuckDB's metadata field order.
The reader walks the row-group list and checks the column path, codec, offsets,
byte lengths and row counts. Chunks must be ordered and non-overlapping.
Padding before a chunk is allowed. The last chunk must end at the footer.
Scanned pages must agree with their declared counts and payload sizes.
The reader decodes RLE and bit-packed definition levels.

For the fixed predicate, a negative exact maximum lets the engine skip an
entire chunk. It requires matching old and new maximum values in the supported
statistics layout. This assumes truthful writer statistics. Skipped pages
are not validated. Files outside the contract could be rejected or misread.
Only the new configurable reader handles the compressed sample.

Run `benchmarks/run.sh` on this Mac with Docker to build and run the native
comparison and differential tests. See [benchmark results](benchmarks/README.md).

## Run the first reader probe

```sh
.tools/zero run-leaf --target linux-aarch64 \
  --code-hex "$(tr -d '\n' < kernels/footer.hex)" --stdin sample.parquet
```

Look for `"resultDec":"172"`. The 230-byte sample's metadata occupies bytes
[50, 222). This leaf checks both PAR1 markers and bounds the little-endian
metadata length against the file size. Zero means invalid or empty. It does
not parse the metadata or decode any rows. The full input must fit in 4096
bytes. The CLI provides the input and emulates the leaf on macOS.

## Tests

With the [test dependencies](#recreate-the-local-tools) installed, run
`.venv/bin/python tests/check_repl.py` to compare SQL answers with DuckDB,
check the v47 digest and exercise rejected queries and recovery.
Run `python3 tests/check_github.py` for local cache tests, or add
`--live` to download and compare the four public blobs with the bundled files.

For the SQL join reader, run these from the project root. The first
command packs and checks every join build. The next two compare the
default with DuckDB on generated Parquet files. The last two audit the
[earlier join study](benchmarks/results/sql-joins/README.md) and
[shared reader results](benchmarks/results/sql-compact/README.md) offline.

```sh
bash tests/sql/layout.sh --stages
.venv/bin/python tests/sql/check_queries.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_joins.py --reader .build/zeroduck-external
.venv/bin/python benchmarks/sql/joins/study.py
.venv/bin/python benchmarks/sql/joins/compact.py
```

To check the reported results without a VM or benchmark datasets, run
`python3 publication/audit.py` and `python3 publication/evidence.py`.
See [the measurement notes](publication/method.md) for the independent
answer replay and the raw paired timings.

The [ZeroLang proof suite](verification/README.md) checks the two complete
kernels and selected instruction ranges in the frozen readers. It uses
ZeroLang 0.17.0 in a separate tools directory. After its one-time setup,
run `bash tests/verify.sh`. Add `--with-emulation` for the independent
ARM64 tests. The additional dictionary and literal search proofs run with
`.venv/bin/python verification/fastpaths/verify.py --with-emulation`.
Those positional tests produced 34 successful proof receipts across
32 specifications. The three positional readers omit `PT_GNU_STACK`.

The SQL reader adds that stack declaration and has [seven local
frontend proofs](verification/README.md#sql-frontend-and-workers).
The [join reader](verification/README.md#sql-inner-joins) adds 24 local
proofs covering the output cap, probe bounds, interval membership,
group references, worker state and wide addition. Three more
[local proofs](benchmarks/results/sql-compact/checks/shared-buffer.json) cover the
scheduler decision, output cursor and a short literal step on the
default image. The [whole-reader
check](verification/reader/README.md) is still blocked. Moving constants
out of executable code exposed unsupported instructions, syscall policy
and function calls. Run `.venv/bin/python verification/whole.py --with-emulation`
to reproduce the checks. Add `--require-whole` to return a failure while
that proof is missing. Keep using trusted input files.

[ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847)
adds three ARM64 vector operations used by the unmodified reader. The
[separate patch check](verification/reader/PAIRWISE.md) proved the original
counter and sum updates in isolation. See the [remaining proof roadmap](PLAN.md#whole-reader-verification-roadmap)
for the open decoder, call, file and worker obligations.

Check the selected readers and their examples with the local tools and
Python environment below. Both tests use Docker on macOS. They need only
the small bundled file.

```sh
.venv/bin/python tests/check_selected.py
.venv/bin/python tests/check_session_example.py
```

The first checks the packed binaries against the recorded digests and
memory layouts. It also exercises both CLI caches, tie handling, missing
columns and the reader selector. The second compares four complete replies
against DuckDB. For the release build and historical layout checks run
`bash tests/layout.sh`. The [evidence checks](benchmarks/results/goal/README.md)
use the existing local benchmark files and binaries.

For the original probes and optional native leaf benchmark, run

```sh
python3 -m unittest discover -s tests
python3 tests/native_count.py
```

The second command is an Apple Silicon hardware benchmark requiring about
800 MB. It verifies and pins the exact count leaf before calling it on
200,000 records of 500 signed integers each. Each record begins with an
i64 cutoff. Python times calls and adds partial counts. It does not read
Parquet. The native test runs outside the ZeroLang emulator's isolation.
Timing includes Python calls and excludes buffer construction.

The old Python/DuckDB prototype lives under `experiments/duckdb/`. Run
`.venv/bin/python experiments/duckdb/query.py sample.parquet amount --gte 50`
to reproduce its answer of 2. The experiments, differential suite and benchmarks use DuckDB.

See [PLAN.md](PLAN.md) for milestones and acceptance tests.

## Recreate the local tools

For the Python tests, add uv and the pinned dependencies. The SQL prompt
and positional reader only need the first command.

```sh
bash examples/setup.sh
uv venv
uv pip install -r tests/requirements.txt
```

## License

ZeroDuck is available under the [MIT License](LICENSE).
External tools and benchmark datasets retain their respective licenses.
