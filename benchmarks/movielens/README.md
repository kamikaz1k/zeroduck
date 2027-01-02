# Reproducing the MovieLens index study

See the [predeclared decision rules](../../INDEX-PLAN.md), the
[index implementation and SQL examples](../../engine/index/README.md) and
[results](../results/movielens/README.md). The tests use the same 32,000,204
ratings in each layout. Timed SQL trials are local to one ARM64 Linux guest
with a warm filesystem cache. A separate loopback test counts HTTP payloads.
The [private R2 study](../results/movielens/PRIVATE-R2.md) adds a shared
range adapter, an independent DuckDB HTTP control, index persistence
and recovery. The [public R2 study](../results/movielens/R2.md) uses
one orders file without uploading any MovieLens data.
A Tailscale proxy can serve the results to a
phone. The data never goes through that proxy.

## Review gaps and next steps

Open [Single node](http://127.0.0.1:8798/movielens/plan#node) to compare
ZeroDuck, DuckDB and Iceblood within one Linux guest. Switch between
startup and the first answer, compare executable sizes and drill into
individual queries. The [public comparison](https://kamikaz1k.github.io/zeroduck/benchmarks.html)
keeps the [four-CPU cloud](../results/hosted/README.md) and
[eight-CPU Apple guest](../results/single_node/README.md) recordings separate.

Open [Capacity](http://127.0.0.1:8798/movielens/plan#limits) for the
[boundary audit](../analytics/CAPACITY.md). Filter by reader, automatic
fallback, hard stop or evidence. Exclude nesting tests to see how the
shape of the test set affects all three engines. Three interactive
examples show how group count changes worker replies and local spill,
and how projecting a second large field can exhaust a worker's memory.
Compare the three ZeroDuck entry points, DuckDB and Iceblood on the
same queries. File counts and OS path controls stay outside the score.

Start with [the network comparison](http://127.0.0.1:8798/movielens/#computeReads).
Change the link and query to compare one, two and four workers under
matched limits. The GET price is a projection. The direct workers use
a local HTTPS replica of the captured data. The [second-host
slider](http://127.0.0.1:8798/movielens/#cpTopology) adds a hypothetical
coordination delay once per two-link query to the matched measurements.
[The crash
drill](http://127.0.0.1:8798/movielens/#computeRecovery) shows how much
work repeats between checkpoints. [The load
test](http://127.0.0.1:8798/movielens/#cpMix) separates throughput, time
in the queue, short and large query p95, missed deadlines and worker
time. [The admission comparison](http://127.0.0.1:8798/movielens/#cpAdmission)
tests allowing a limited number of passes for earlier deadlines. See
the [study and replay instructions](../results/platforms/compute.md).

The [worker pool](http://127.0.0.1:8798/movielens/#platforms) compares
fixed and automatic sizing. Try the [shared queue](http://127.0.0.1:8798/movielens/#sharedQueue)
to see why a miss can wait behind a larger read, then inspect a
[lost worker node](http://127.0.0.1:8798/movielens/#poolFailure),
[two coordinator restarts](http://127.0.0.1:8798/movielens/#poolLedger) or
[1.95 million file entries](http://127.0.0.1:8798/movielens/#poolDirectory).
These [runtime tests](../results/platforms/README.md) used local AWS
emulators and EKS Distro nodes on one Mac. The real R2 section has a
different transport and workload.

The [local worker chart](http://127.0.0.1:8798/movielens/#scatter)
compares one, two and four CPUs. Switch between real CELLxGENE reads,
nearby and scattered matches in a logical PB, and a million-group spill.
Expand the raw timings to see outliers. [S13](http://127.0.0.1:8798/movielens/plan#S13)
records what passed. [S14](http://127.0.0.1:8798/movielens/plan#S14)
compares the planned direct R2 path with the tested Mac relay and local
emulators. [S17](http://127.0.0.1:8798/movielens/plan#S17) shares existing
workers. The [S20 example](http://127.0.0.1:8798/movielens/plan#S20)
shows how quiet periods, startup and draining affect worker time. Kubernetes owns changes to
the replica count. ZeroDuck assigns work to available slots.
[The local trial](../results/platforms/capacity.md) varied membership
during a merge and measured time to start and drain. Testing across
two machines is [still open](../../TPCH-PB-PLAN.md#compute-priorities).
One [HTTPS mirror](../results/platforms/mirror.md) serves every worker.
The [S19 example](http://127.0.0.1:8798/movielens/plan#S19) shows how
partitioning complete groups by key changes the work left for the coordinator.
Both are illustrations. Managed Lambda and EKS trials are deferred.
[Next three priorities](http://127.0.0.1:8798/movielens/plan#priorities)
links each proposed target to the exact benchmark and metric behind it.
The [worker timeline](http://127.0.0.1:8798/movielens/#capacityBoard) shows
why an operator must wait before stopping a reader. The paired charts
separate total worker time from admission time, object GETs from Linux
traffic, and temporary spill writes from recovery or remote storage.
Use the metric selector to share a particular comparison. These runs
use a local HTTPS mirror. No managed clusters or live R2 are involved.
Change the study to see what goes into one [task](http://127.0.0.1:8798/movielens/?capacity=small&capacityMetric=tx#capacityBoard)
or step through the [loss of one worker](http://127.0.0.1:8798/movielens/?capacity=retry&capacityMetric=gets#capacityBoard).
The [measurement notes](../results/platforms/capacity.md) explain how
to reproduce each comparison and interpret the host conditions.
The [S18 task window](http://127.0.0.1:8798/movielens/plan#S18) illustrates
how a fixed number of task records supports a much longer query.
[Analytical SQL](http://127.0.0.1:8798/movielens/?qa=sales&cost=ms#sqlLab)
shows how two partial results can qualify for HAVING only after merging.
Choose the query and cost to compare timed results, network bytes, CPU
and local writes. The [SQL study](../results/analytics/README.md)
separates the ordinary cases from an index miss and forced spill.

[Large queries](http://127.0.0.1:8798/movielens/#stagedSQL) compares
measured times, read and message bytes, spill, and Linux network counters
where available. Its DuckDB control runs inside the same fixed pool.
Changing the case or metric on the live report updates the shareable link.
For example, the [worker loss comparison](http://127.0.0.1:8798/movielens/?read=network-resume&measure=interfaceTx#stagedSQL)
selects the Linux traffic measured across the four workers, coordinator
and local storage service.
The [measured merger comparison](http://127.0.0.1:8798/movielens/#peerMerge),
[Iceberg writer](http://127.0.0.1:8798/movielens/#icePublisher) and
[distributed SQL](http://127.0.0.1:8798/movielens/#distributedSQL) have
separate sections. The SQL panel keeps the local and simulated
bandwidth-limited runs separate. The [coverage table](http://127.0.0.1:8798/movielens/plan#coverage)
distinguishes the worker pool from the single streaming reader.
The run selector keeps the original set of 87 timings separate from
the 86 completed timings with the revised worker. The direct DuckDB
control on one CPU has only two samples in that rerun. The
[worker panel](http://127.0.0.1:8798/movielens/#sgPortable) lets you
change the per-process address limit. It shows results for tiny fixtures.

The live header includes whole GiB currently available on the Mac or
other host serving this directory. Polls refresh that number independently
of the archived results. The warning below 24 GiB reflects the default
host margin. The [benchmark guard](../scatter/README.md#disk-space) also
allows for estimated writes. Offline exports omit the live reading.

Run `python3 benchmarks/movielens/live.py --serve` from the repository root.
Open the [roadmap](http://127.0.0.1:8798/movielens/plan), or choose
**Gaps & to-dos** in the benchmark report. The server binds to loopback.
It reads the reviewed [project plan](../../ROADMAP.json) and serves one
page with no external assets or write endpoint. No dataset or R2 access
is needed. Open tabs check for a newer revision each minute while visible.

- Click either goal to filter the worklist. Choose **Gaps** or **Verified**,
  use the filter next to search for dependencies, or press `/` to search.
  A partial item works in a narrower setting. A missing item still needs
  implementation or its stated validation. Counts give equal weight to
  tasks regardless of effort.
- Open a task to see current behavior, remaining work, acceptance checks
  and evidence. Link to an ID with `#S01`. Use `#coverage` for the three
  SQL modes and six TPC-H batches, or `#changes` for the decision log.
- Open **Checks** with `#checks` for the last recorded offline run, proof
  boundaries, versioned readers and configuration limits. It reads a
  projection of [the workspace record](../../workspace/README.md) and
  has no access to run logs through the page. A missing or incomplete
  record leaves the other tabs usable. S12 tracks scatter/gather across
  readers separately from scattered matches in a single R2 query.
- **Save** keeps a task and an optional note in this browser. **Copy review**
  copies the visible saved items and notes. The link button shares only the
  task URL. Notes do not change project status or sync between devices.
- The first live visit establishes a baseline in this browser. Future
  versions show changes in priorities, tasks, dependencies, acceptance
  tests and coverage until you choose **Mark reviewed**. The decision
  log remains available after that. Browser storage is optional.

For an offline copy, run
`python3 benchmarks/movielens/live.py --export-roadmap /tmp/ZeroDuck-Roadmap.html`.
The roadmap works on its own. Keep the adjacent file ending in
`-benchmarks.html` for the linked measurements.

### Updating the roadmap

Edit [ROADMAP.json](../../ROADMAP.json) as part of a milestone update.
Preserve task IDs so saved notes and links remain useful. Set `focus` to the
next experiment that can start and keep `headline` to a single sentence.
If a local experiment can use the tested part of a partial dependency,
explain the specific evidence in `startWith` under that dependency’s ID.
The task still requires every dependency in `needs` to be verified before
it can count as verified. When a goal,
priority or scope changes, prepend a dated entry to `changes` with the reason
and affected IDs. Update `reviewed` and any affected goal summary, task state,
SQL matrix and TPC-H evidence together. A new timing alone cannot move a
task to verified. Record the actual result, scope and source. A finished
experiment can leave a broader capability open.

Run these offline checks before refreshing the review.

```sh
python3 -B -S benchmarks/movielens/test_roadmap.py
python3 -B -S benchmarks/remote_stream/report.py --check-dashboard
python3 -B -S benchmarks/stream/report.py --check-dashboard
```

The roadmap checks references, dependencies, query coverage, selected
measurements, format limits and offline links. The other checks compare
the benchmark charts against archived trials. The explicit review date
is independent of the time of the last benchmark.

## Verify the published measurements without the dataset

From the repository root, in the project Python environment with NumPy,
run the following commands. The first recomputes medians, pooled p95s, all
five paired ratios and totals from the compressed CSVs. It checks binary
hashes, order balance, completeness and file counts. The original keys and
answers are available only to the local validation path.

```sh
.venv/bin/python benchmarks/movielens/audit.py
.venv/bin/python benchmarks/movielens/stream_stats.py
python3 benchmarks/movielens/live.py --serve
```

Open [the local report](http://127.0.0.1:8798/movielens/). The server
binds loopback only. It serves the HTML and aggregate JSON at fixed paths,
with no file browser or arbitrary query endpoint. A completely static copy
can also be exported.

```sh
python3 benchmarks/movielens/live.py --export /tmp/movielens.html
```

The one-sentence goal stays at the top of the page when new entries
appear in the research log. Change it when the focus changes. Existing
tabs pick it up on the next refresh. A finished report labels the same
sentence as the study goal.

The [isolated R2 study](../results/elastic/README.md) appears at `#exchange`.
Use `#exReads` for direct worker replies and optional disk checkpoints,
`#exRecovery` for the coordinator interruption replay and `#exIllustration`
to change the size of worker replies. `#exLive` covers the earlier R2
checkpoint experiment, including compression at `#exCompare` and parallel
index requests at `#exWindows`. The live headroom indicator reads the
Mac's drive. The portable chart shows the saved query measurements.

The report also carries the [five index experiments](../results/census/PROTOCOL.md).
Append a section name to the report URL to open it directly on a phone.
Use `#roadmap` for the overview, `#rdCard` for the current visual,
`#rdGrowth` for update costs by table size, `#rdMix` for the R2 traffic
calculator, `#rdCapacity` for size projections and `#rdSafety` for
correctness checks. The same links work in an exported copy.

```sh
python3 benchmarks/movielens/live.py --goal 'Check that searches find new records while the index catches up.'
```

## Recreate the data locally

Use a clean checkout or a separate output tree to retain the first run.
The checked-in summaries contain digests of the private local timings.
Reusing a run tag requires its matching raw file. The scripts reject partial
runs and do not silently overwrite a completed trial.

The host needs the project's pinned ZeroLang packer, the proof environment
described in [verification](../../verification/README.md), Capstone, Python
with PyArrow 26.0.1, DuckDB 2.0.1 and NumPy 2.5.5, and the
[Apple benchmark guest](../vm/README.md) with gcc and GNU userland. The
guest has no network access. It mounts `benchmarks/`, `.build/runtime-bin/`
and `.build/vm-input/` read-only at `/scripts`, `/binset` and `/inputs`.
Only the DuckDB Linux ARM64 CLI in `/store/parquet/duckdb` is needed from the
existing volume. Guest work happens in `/tmp/ml32`. The older analytical
benchmark data is untouched. Allow several GB for host and guest scratch.

Read the [GroupLens terms](https://files.grouplens.org/datasets/movielens/ml-32m-README.html)
before downloading. For commercial or revenue-bearing use, obtain permission
from GroupLens. Do not commit the data, its transformations, per-query text,
answers or sidecars. Credit F. Maxwell Harper and Joseph A. Konstan,
[The MovieLens Datasets](https://doi.org/10.1145/2827872).

```bash
export ML_RESULTS="$PWD/.build/ml32/reproduced"
mkdir -p .build/ml32 .build/runtime-bin "$ML_RESULTS"
curl -fL https://files.grouplens.org/datasets/movielens/ml-32m.zip \
  -o .build/ml32/ml-32m.zip
for tool in prepare workload check group-data pages page_cost replay_data delta-check ingest_check stream_data; do
  .venv/bin/python "benchmarks/movielens/$tool.py" || exit 1
done
bash tests/sql/layout.sh
cp .build/zeroduck-shared .build/runtime-bin/sql-compact
bash benchmarks/movielens/pack.sh
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/stage.sh
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/build-run.sh u32 m32 u128 u1
bash benchmarks/movielens/verify.sh
.venv/bin/python benchmarks/movielens/synthetic.py
```

`prepare.py` verifies the archive and CSV checksums. Rating stars are read
as decimal values and encoded in half-stars. Every group is read back and
checked before timing. Four layouts have 256 groups with 125,001 rows each
except for the shorter last group. All have Snappy compression, dictionary
encoding and statistics. The user-ordered files preserve the CSV order.
The movie-ordered control is stable, preserving user order within a movie.
The source and layout manifests include hashes, sizes and writer settings.

`workload.py` derives expected answers from the CSV arrays. Its deterministic
hash partition separates development from held-out movie IDs. Each of five
disjoint popularity strata supplies 40 development and 10 held-out keys.
The top 1% is assigned first. Another 50 draws per split sample by rating
frequency with replacement. User and pair queries, rare and mixed IN lists,
AND filters, OR, a missing movie and an unfiltered sum supply separate
controls. These are simulated workloads. Neither mix describes production
traffic.

The two independent index oracles read Parquet membership and original
source coordinates. They check complete catalog digests including membership
bits, offsets, tags, counts and order. `verify.sh` checks the packed executables,
emulates SQL binding, runs local proofs, checks invalid inputs and runs
the existing valid and rejected SQL cases. `synthetic.py` uses a separate
generated dataset with irregular page boundaries, NULLs, repeated inputs,
V1 and V2 pages, PLAIN and dictionary encodings.

## Run all four configurations together

Run only one timing command at a time. [runs.tsv](runs.tsv) contains the
exact trial list. For a quick smoke test, run just `01-pilot`. Use
`--suite dev`, `--suite hold` or `--suite all` for a complete sequence.
The program publishes each summary only after its entire run validates.
Run the same server with the same `ML_RESULTS` to inspect local progress.
The audit records the slowest divided by the fastest complete measured
pass, summed across every engine and family. The dashboard flags a ratio
of at least 1.5×. This is a post hoc warning about variable conditions.
It changes neither the predeclared gates nor the list of included samples.

```bash
.venv/bin/python benchmarks/movielens/live.py 3 'Running trials' 'Checking every result against CSV totals.'
.venv/bin/python -u benchmarks/movielens/campaign.py 01-pilot
.venv/bin/python -u benchmarks/movielens/campaign.py --suite dev
.venv/bin/python -u benchmarks/movielens/campaign.py --suite hold
```

| Router | DuckDB + index | ZeroDuck + index |
|---|---|---|
| external | Shared probe chooses files | Same probe and ordered paths |
| bound | Same file probe | SQL-bound file lookup |
| groups | File probe | External group selector |
| grouped | File probe | SQL-bound group mask |
| capped | File probe | Same group mask with fewer workers for sparse masks |
| paged | File probe | Capped reader with page hints |
| matched | SQL row ranges from the group bits | Capped group reader |

Each trial also runs the ordinary DuckDB and unmodified ZeroDuck readers
on the full file list. The C driver handles transport, calls the ZeroLang
probe and renders SQL. The structured requests contain keys and predicates,
with no catalog results. Both scan engines receive SQL and the full
predicate. ZeroDuck also receives matching argv paths. The CLI checks the
literal list against those paths before binding. DuckDB group filters use
`file_row_number` with actual verified group boundaries. The UNION ALL
branches partition the input occurrences. Each branch uses complete
predicates. No pre-aggregation is pushed into a branch.

The monotonic clock includes lookup, path construction, SQL formatting,
parsing, planning and result consumption. A fresh command's clock includes
exit. Workload generation and snapshot admission precede the timer.
Default service mode keeps the DuckDB CLI and external probe resident.
ZeroDuck starts a process per request. Fresh mode starts both engines and
any required probe per request. A single file bypasses the external file
probe. All cases use warm storage. The CPU set is the same per arm. DuckDB
receives a matching thread limit. ZeroDuck can schedule up to eight workers
inside that CPU set. The two engines share a CPU budget and may use different
numbers of workers.

Two unmeasured passes precede eight measured passes. Query order is
randomized each pass. The four arms rotate across all four execution
positions twice for each query. The primary summary uses the median of
each key's eight timings, then reports the median over keys. The p95 pools
all measured requests. Ratios are geometric means of paired per-key
medians. Confidence intervals resample whole predicates in 3,000 bootstrap
draws, keeping duplicates clustered. A single repeated control has no
between-key interval. Total-time ratios sum every timed request for each
arm before dividing. They give greater weight to slow requests.

## Profile and replay changes separately

```bash
.venv/bin/python benchmarks/movielens/inspect_reads.py u32 m32
.venv/bin/python benchmarks/movielens/profile_ranges.py u32 u1
.venv/bin/python benchmarks/movielens/planner.py u32 u1
for fmt in binary text; do
  bash benchmarks/vm/guests.sh apple env FORMAT="$fmt" PASSES=8 \
    bash /scripts/movielens/replay.sh >".build/ml32/refresh-$fmt.out" \
    2>".build/ml32/refresh-$fmt.log" || exit 1
  .venv/bin/python benchmarks/movielens/replay-check.py "refresh-$fmt" 8 || exit 1
done
bash benchmarks/vm/guests.sh apple env PASSES=4 ONE_WRITER=1 \
  bash /scripts/movielens/cost.sh u32 m32 u128 u1 g256 \
  >.build/ml32/construction.csv 2>.build/ml32/construction.err
bash benchmarks/vm/guests.sh apple env PASSES=4 ONE_WRITER=1 \
  bash /scripts/movielens/maintenance.sh \
  >.build/ml32/maintenance.csv 2>.build/ml32/maintenance.err
.venv/bin/python benchmarks/movielens/cost_analysis.py
.venv/bin/python benchmarks/movielens/audit.py
```

The extra profiles are for the first four development cases per family,
or all available when fewer. DuckDB JSON supplies its reported bytes,
group counts, binding, CPU and peak buffer figures. The separate instrumented
ZeroDuck images count successful opens, unique path arguments, group entries
and predicate pages skipped. They do not measure physical disk traffic.
Per-request process usage comes from Linux wait4. In resident mode per-query
zeros for D and D+i mean unavailable. Their combined process totals appear
in the run log. Peak resident set size represents the largest recorded
process. The sum across simultaneously live processes is unavailable.

The cost runs distinguish raw extraction and merge from a complete
publication with digest checks and a pointer update. Initial hashing of
the table and pinning a generation have their own measurements. The
per-change and batched replays compare identical final generation hashes.
See [the snapshot contract](../../engine/index/README.md#correctness-boundary)
for what is and is not checked.

## Follow a stream of committed files

The [directory and decoded-column protocols](../../engine/index/README.md#updating-just-one-file)
are independent of the timing harness. Both engines use the same external
directory. C supplies paths and versions, schedules arrivals and transports
bytes. It loads no expected SQL answers. The host oracle independently
replays commits against CSV arrays.

```bash
.venv/bin/python benchmarks/movielens/stream_campaign.py stage capture
.venv/bin/python benchmarks/movielens/stream_campaign.py merge:merge:68:1
.venv/bin/python benchmarks/movielens/stream_campaign.py sweep
.venv/bin/python benchmarks/movielens/stream_campaign.py \
  pin100:lease:100:16 pin500:lease:500:12 pin1000:lease:1000:12 \
  long100:lease:100:120 long500:lease:500:120
.venv/bin/python benchmarks/movielens/stream_campaign.py \
  combine100:combine:100:120 combine500:combine:500:120
.venv/bin/python benchmarks/movielens/stream_campaign.py \
  repeat-base100:lease:100:120 repeat-combine100:combine:100:120 \
  repeat-combine500:combine:500:120 repeat-base500:lease:500:120
.venv/bin/python benchmarks/movielens/stream_stats.py
```

Use `tag:mode:rate:seconds` for an individual run and a fresh tag for each
trial. See [stream](../results/movielens/stream/) for configurations and
[timings](../results/movielens/timings/) for redacted samples. Keep one
measurement active at a time. `stage` checks the combined digest of 572
key vectors against the CSV, separately for each builder. `capture`
measures four alternating full builds per method and layout. It checks
the complete catalog byte for byte. Frames follow actual Parquet metadata.
The 256-group experiment represents the same groups as the one-file control.

The first two reuse runs missed the lag target under heavy host load. To
keep all results visible, run the four `repeat-` trials separately with
the same guest executable. The order puts the ordinary writer first at
100/s and last at 500/s. Starting with the repeats, the host records its
one-minute load average before the guest command, every ten seconds and
at exit. These samples give context for scheduling delays. No sample is
used to rescale timings or discard a trial.

| Mode | Scope |
|---|---|
| live | Open each arriving Parquet file. Extract the sorted keys in a new process. Install in the resident index. |
| decoded | Feed the decoded INT32 column to a resident builder. Includes a local read, IPC, sorting, deduplication and installation. |
| lease | The same decoded input, protecting one pinned snapshot while a second physical slot accepts newer versions. Pin timings include any wait for publication. |
| combine | Same pin. For a verified pure merge, feed the sixteen parent vectors into ZeroLang in place of the compacted column. |
| cached | Load an existing local membership, validate its structure and install it. Extraction is outside this clock. |
| merge | Compare folding all cached memberships with installing a single cached file. No simultaneous reads. The 68 steps include four compactions. |

The stationary control holds eight small arrivals open. Active tests keep
28 base files, the last eight compacted groups and up to 16 additional small
files. Every 17th commit replaces the 16 small files and evicts the oldest
compacted group. The same trace repeats with newer version tokens. Fresh
probes check the first pair in the latest committed file. For each set of
four reads the snapshot stays pinned while publication can advance.
Indexed readers can therefore see different conservative supersets of the
same rows. The oracle checks each mask at its actual publication point.
Empty masks fall back to a scan. Unsupported queries see the whole list.
Every run also includes reads against an initially empty directory.

The combine test consumes the complete non-null key lists from the last
sixteen files, with no grouping work in the harness. The same ZeroLang
builder deduplicates their concatenation. The harness checks ordinal,
frame size and row conservation. The input generator also verifies the
compacted rows against the original CSV slices. The initial compacted
files have no buffered parents and use their own decoded columns.
The preparation command runs all three extraction paths through the
same independent digest check. Use `stream_campaign.py restage` to
repeat preparation after changing the guest driver.

The lease control lets the snapshot owner retain a revision until all four
arms finish. Each logical slot has two physical choices. Mapping and pinning
happen under the same mutex as publication, before any lookup. Future commits
use the other slot if necessary. The driver stores only version identities
for pinning and never checks key membership itself. The same ZeroLang directory
serves all variants. Per-snapshot pin cost is recorded separately in microseconds,
including lock wait. A single client's pin is released on the next snapshot or
at the end of the read loop. This bounded scheme assumes one pinned reader.
Multiple simultaneous snapshots require general reclamation and a retention
budget. The slower arms may run tens of milliseconds after the common pin.
Do not interpret that exposure as the ordinary delay of an isolated request.

Lag starts at the scheduled commit and ends at the directory acknowledgement.
Arrivals never wait for publication. The writer drains any queue after
timed reads end. Throughput during load and including the drain are
separate. One writer runs alongside one client issuing the four arms in
rotation, all on the same four CPUs. A full cycle contains 54 ordinary
cases plus 14 fresh probes. Balanced metrics omit incomplete cycles and
fresh probes. Arrival files, compactions and decoded columns already
exist. The timer excludes source writes, admission hashing, any remote
connection and a durability barrier. These are simulated commits.

## Measure HTTP traffic without a public endpoint

The transport diagnostic uses a temporary random path and port bound to
127.0.0.1 on the host. Only the 32 frozen inputs are served, using HEAD and
GET with single byte ranges. The host requires DuckDB's signed httpfs
extension for its exact platform and version. Here is the Apple Silicon
invocation for this experiment.

```bash
curl -fLsS https://extensions.duckdb.org/v2.0.1/osx_arm64/httpfs.duckdb_extension.gz \
  -o .build/ml32/httpfs.duckdb_extension.gz
gzip -dc .build/ml32/httpfs.duckdb_extension.gz >.build/ml32/httpfs.duckdb_extension
.venv/bin/python benchmarks/movielens/wire.py --smoke
.venv/bin/python benchmarks/movielens/wire.py
.venv/bin/python benchmarks/movielens/wire.py --metadata
.venv/bin/python benchmarks/movielens/stream_campaign.py publish
```

The 50 held-out equalities use independently verified file and group masks.
Direct DuckDB uses a fresh in-memory instance with default Parquet I/O
and a second identical statement on that connection. A second path stages
projected chunks in private, sparse temporary files. It knows file lengths,
reads the tail and exact header and fetches compressed movie and rating
chunks including dictionaries. The gap control merges ranges separated by
at most 256 KiB. The host and guest must reproduce the original answer.
The temporary cache represents one fixed projection and mask only.

The metadata control uses the same 50 queries, with only the exact headers
and 16 KiB tails loaded once per file for one pinned snapshot. It repeats
all projected data requests for full, file and group selection. It charges
the 32-file metadata fill separately. The server must observe exactly
two fewer GETs per selected file than in the cold run, and the difference
in bytes must equal the removed headers and tails. DuckDB's immediate
repeat is a different case because it may already have the column data.

The server stops before guest validation. Only request counts, payload
bytes and per-case counters remain. The experiment excludes HTTP headers
on the wire, TLS, object discovery, authentication and index transfer.
It provides no remote elapsed time. See [the scale model](../../INDEX-SCALE.md).

## Run the remote comparison

To check the published [R2 results](../results/movielens/R2.md) offline,
use the Python dependencies listed above and leave `ML_RESULTS` unset.
The audit rechecks each pair, recomputes the summaries and refreshes the
remote section of `overview.json`. It never contacts Cloudflare. Use Python
with assertions enabled for all the scripts.

```sh
.venv/bin/python benchmarks/movielens/remote_audit.py
.venv/bin/python benchmarks/movielens/remote_check.py
mkdir -p .build/ml32
python3 benchmarks/movielens/live.py --export .build/ml32/report.html
```

For a new public trial use a separate results directory. The offline
Apple guest needs the five pinned executables checked by [remote.sh](remote.sh).
If they are already staged by the stream experiment, skip the build and
copy commands. For just the public file, MovieLens data is unnecessary.
The native DuckDB control needs the signed host extension from the
[HTTP setup](#measure-http-traffic-without-a-public-endpoint).

```bash
export ML_RESULTS="$PWD/.build/ml32/reproduced-r2"
mkdir -p "$ML_RESULTS" .build/ml32/remote .build/runtime-bin
bash tests/sql/layout.sh
cp .build/zeroduck-shared .build/runtime-bin/sql-compact
bash benchmarks/movielens/pack.sh
container exec zerolang-parquet bash -ec '
  mkdir -p /tmp/ml32
  cd /tmp/ml32
  cp /binset/sql-compact zero
  cp /inputs/ml32/keys keybuild
  cp /inputs/ml32/{delta,ingest} .
  chmod +x zero keybuild delta ingest'
url=$(PYTHONPATH=benchmarks/movielens .venv/bin/python -c 'from remote_data import ORDERS_URL;print(ORDERS_URL)')
curl -fsS "$url" -o .build/ml32/remote/orders.parquet
.venv/bin/python benchmarks/movielens/remote_run.py control orders --mode local
.venv/bin/python benchmarks/movielens/remote_direct.py local
.venv/bin/python benchmarks/movielens/remote_refresh.py local
```

The fixture must match the SHA-256 and size in the scripts. It supplies
reference answers, index input and expected range hashes. Public mode
always fetches the timed ranges over HTTPS. It checks the ETag and byte
range on each response and hashes each data range after timing.
Run a single bounded pass against the [published DuckLake example](https://ducklake.select/docs/stable/duckdb/guides/using_a_remote_data_path).
Use local mode for repeated development runs. The initial measured
public pass and both controls together fetched less than 1 GB.

```bash
.venv/bin/python benchmarks/movielens/remote_run.py 01-orders orders --mode public --workers 4
.venv/bin/python benchmarks/movielens/remote_direct.py public
.venv/bin/python benchmarks/movielens/remote_refresh.py public
.venv/bin/python benchmarks/movielens/remote_impact.py build
.venv/bin/python benchmarks/movielens/remote_audit.py
```

The impact model uses the `01-orders` tag as its fixed reference. These
scripts keep local trials in `.build/ml32/remote`. New network observations
go under `$ML_RESULTS/remote` and `$ML_RESULTS/remote-controls`. They reject
duplicate run tags. Keep private keys, per-query answers and raw source
files out of the results directory. The live server uses its own
`ML_RESULTS` setting.

### Private MovieLens replay

Use the existing stream preparation, including `stream_data.py` and
`stream.sh prepare`. Point `ML_RESULTS` at the stream results directory.
The optional `--observed` flag requires the checked `long100`, `long500`,
`repeat-base100` and `repeat-base500` schedules and their timing CSVs there.
One key per band (`--limit 1`) runs 50 statements per rate, or 70 with both
measured schedules. Use local mode to verify the file list, SQL answers
and expected traffic before transferring data.

```bash
export ML_RESULTS="$PWD/.build/ml32/private-replay"
mkdir -p "$ML_RESULTS"/{stream,timings,remote-controls}
root=benchmarks/results/movielens
cp "$root"/{source,stream-input}.json "$ML_RESULTS/"
for tag in long100 long500 repeat-base100 repeat-base500; do
  cp "$root/stream/$tag.json" "$ML_RESULTS/stream/"
  cp "$root/timings/stream-$tag.csv.gz" "$ML_RESULTS/timings/"
done
cp "$root"/remote-controls/movie-observed-{100,500}.json "$ML_RESULTS/remote-controls/"
.venv/bin/python benchmarks/movielens/remote_run.py local-100 movie --mode local --rate 100 --limit 1 --observed
.venv/bin/python benchmarks/movielens/remote_run.py local-500 movie --mode local --rate 500 --limit 1 --observed
```

For actual private use, choose a dedicated **private** Standard R2 bucket
whose name starts with `zeroduck-`, in an enabled account with Wrangler
access. Only upload a dataset you may store there. Cache Wrangler
4.177.0 once with `npm exec --yes --package=wrangler@4.177.0 -- wrangler --version`.
Authenticate Wrangler on the host. No cloud credentials enter the guest.
To include the local binding check without touching a remote bucket, run
`ML_TEST_LOCAL_BINDING=1 .venv/bin/python benchmarks/movielens/remote_check.py`.
Setting `ZERODUCK_R2_BUCKET` and using `--mode r2` writes immutable
objects under `objects/` and makes billable requests. Objects remain
private in that bucket until removed by the owner or a lifecycle rule.

```bash
export ZERODUCK_R2_BUCKET=zeroduck-your-private-bucket
.venv/bin/python benchmarks/movielens/remote_run.py private-100 movie --mode r2 --rate 100 --limit 1 --observed
.venv/bin/python benchmarks/movielens/remote_run.py private-500 movie --mode r2 --rate 500 --limit 1 --observed
.venv/bin/python benchmarks/movielens/remote_audit.py
```

The private adapter uses a loopback Wrangler process with a
[remote binding](https://developers.cloudflare.com/workers/local-development/).
It verifies one uploaded object through an independent Wrangler download.
The timed path includes the bridge. The scripts publish no Worker or public
URL. Each pin uses a deterministic timestamp across 120 seconds. The fixed
delays are 0, 10, 100 and 1,000 ms. The recorded schedules use the last
acknowledgement by that timestamp. We count only live files for which the
exact version is still missing. Under this replay a compaction output
retires after 136 commits, or 272 ms at 500 changes/s. That limits how
much additional traffic this particular replay can show.

The [local preflight observations](../results/movielens/R2.md#local-movielens-preflight)
were copied to `remote-controls/movie-observed-{100,500}.json` after
validation. They stay out of the dashboard’s live R2 measurements.

### Isolate append, compaction and index update costs

Use the same prepared stream, pinned executables and private bucket.
The optional controls below have their own result files. Run them in
sequence to avoid competing with the main timing runs. Local controls
use the host, guest and optional offline Wrangler emulator. R2 controls
check and upload missing private objects, then run actual range requests.
Use a separate `ML_RESULTS` directory with the stream inputs and
preflight records to avoid overwriting published results.

```bash
.venv/bin/python benchmarks/movielens/remote_window.py local
.venv/bin/python benchmarks/movielens/remote_burst.py local
.venv/bin/python benchmarks/movielens/remote_native.py local
.venv/bin/python benchmarks/movielens/remote_publish.py local
.venv/bin/python benchmarks/movielens/remote_boundary.py local
.venv/bin/python benchmarks/movielens/remote_population.py --build
.venv/bin/python benchmarks/movielens/remote_window.py r2
.venv/bin/python benchmarks/movielens/remote_burst.py r2
.venv/bin/python benchmarks/movielens/remote_native.py r2
.venv/bin/python benchmarks/movielens/remote_publish.py r2
.venv/bin/python benchmarks/movielens/remote_boundary.py r2
.venv/bin/python benchmarks/movielens/remote_audit.py
unset ML_RESULTS
.venv/bin/python benchmarks/movielens/remote_check.py
```

The partition control uses the first 64 append files, all four matching
compaction outputs, and eight deterministic movie IDs. It verifies both
projected columns against the original CSV arrays and checks every
compacted movie membership against the union of its inputs. A selector
from the ZeroLang index determines which original compressed ranges to
fetch. SQL still evaluates the predicate and aggregates. Each distinct
coverage gets a timed observation per engine and movie. Several delays
can have the same set of pending merged files.

The burst control runs two passes in opposite order per rate and method.
The writer starts with the decoded movie keys. Remote backfills read the
compressed movie column with one or four requests in flight and launch
a Parquet extractor per file. Completions publish in file order. Lag
runs from simulated visibility until a real in-memory index acknowledgement.
Both remote paths prefetch file headers and footers outside the clock.

The private native control loads the same pinned host `httpfs` extension
as the public control. A read-only loopback handler forwards every HEAD
and GET chosen by DuckDB to the pinned objects. It checks remote bytes
against a local reference and never serves that reference on failure.
Each cache starts empty and serves one immediate repeat. Compare this
control separately from the matched guest trials.

The publication experiment sends the actual `ZDK1` vectors back from
the guest and writes 272 immutable segments and eight manifests under
`indexes-v1/` (about 6.72 MB). The parent SHA-256 manifest identifies
a snapshot. These are private derived data. Preserve the local
`.build/ml32/remote/publish-roots.json` receipts for the boundary run.
The publisher refuses to overwrite them. Use a fresh work directory to
repeat the experiment. It creates new generations, so repeated publication
adds storage. The offline run uses Wrangler local storage and does not
write to R2.

Recovery reopens the stored index with the known root, checks the generation,
file hashes, order, lengths and vector hashes, then verifies conservative
lookup in a fresh guest. The boundary replay reads one manifest and its
four segments before timing. It constructs the exact set of local and R2
acknowledgements observed after 64 arrival intervals, including holes.
Both engines execute each distinct coverage once per case plus full scans.
The timing excludes discovery of coverage, which a real serving system
would need to implement. See the [persistence results](../results/movielens/PRIVATE-R2.md#saving-and-recovering-the-real-index).

The population script is a separate local calculation. It checks the
compressed sizes and every timed preflight selection, then applies
each snapshot to all movie IDs with at least one live rating. It never
estimates wall time. Run it without `--build` to audit archived results.
The audit also compares observed private replays to their local preflights
when the latter are present.

## Estimate the cost of batching updates

After both long runs, use the same adapter to meter the 544 changing
objects, each with one row group. The host checks both projected columns
in full against the original immutable files. The fixture runs on a
temporary loopback port. No remote publisher is contacted.

```bash
.venv/bin/python benchmarks/movielens/batch_cost.py
.venv/bin/python benchmarks/movielens/stream_campaign.py publish
.venv/bin/python benchmarks/movielens/stream_stats.py
```

The replay pins each snapshot at the original start time, before the
four SQL executions. It uses only the five equally represented movie
bands in complete cycles. The update timestamps include any measured
queueing and service delays. Compare the last acknowledged prefix at
pin time with the last prefix at a 10 ms, 100 ms or 1 s clock boundary.
Acknowledge an update exactly on a boundary in that batch. Each nonempty
batch costs one modeled upload. Include the last flush after arrivals end.
A summary can be omitted from that batch if it was superseded within
the same prefix. This assumes old readers retain their pinned index or
can scan any unknown file in their own snapshot.

The cold read penalty is the sum of GETs and response bytes for live
files missing coverage that contain no matching key. Compare against
the same snapshot with complete coverage. Each file is charged once
per lookup. Count no reuse across lookups, no unneeded transfer for a
file already containing the key, and no extra work for a retired version.
All selected probes have a hit. An empty candidate set is a separate
case that this prototype conservatively sends to the normal full reader.
The baseline 28 files start fully covered. The rotating window caps the
penalty at 24 files. No result here bounds a larger window or the latency
of real remote persistence.

To isolate the network effect of changing lag, the model also holds
the query, pin time and snapshot fixed across every two-minute run at
the same rate. It takes the original 380 pins from `long100` or
`long500` and substitutes only the observed index completion times.
The check requires identical version numbers, scheduled arrivals, row
counts, source sizes and vector lengths. This estimates how the same
clients would be affected by a slower publisher. It does not use the
number of queries a busy machine actually completed as the sample size.
