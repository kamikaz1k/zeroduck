# Gigabyte-scale index updates

The [five-goal study](STUDY.md) covers live commits, parallel publication,
native SQL selection, worker throughput and scattered lookups. It includes
the [read-only SQL example](STUDY.md#read-a-pinned-version-with-sql)
and [offline audit](STUDY.md#offline-checks). See the
[protocol and trust boundaries](../../INDEX-PROTOCOL.md) before using an
empty selection to skip a scan. Older studies below use distinct clocks.

The 6.64 GiB raw `frames` file is disposable. The private Iceberg tests, SQL
comparisons and offline results audit do not need it. After evicting it,
run `.venv/bin/python benchmarks/census/frame_cache.py --restore` before
the older raw ingestion or full bulk-file checks. This reconstructs it
from retained Parquet, verifies the recorded SHA-256 and declines to
overwrite an existing file. Omit `--restore` to check reconstruction
without writing the file.

[Study plan](../../CENSUS-PLAN.md) · [Measurements and limits](../results/census/README.md) · [ZeroLang index tools](../../engine/index/README.md)

This optional study reuses the DuckDB 2.0.1 Linux ARM64 CLI and the same four ZeroLang images as the [private MovieLens benchmark](../movielens/README.md). A fifth optional ZeroLang image consumes compressed dictionary frames. The release SQL reader is unchanged.

The [DuckDB extension comparison](../results/census/DUCKDB-INDEXES.md)
tests which work DuckDB can do itself. The [SQL probe](duckdb-index-probe.sql)
uses eight original files, a native lookup table and Parquet row-group
filters. Its HTTP measurements use loopback and stay separate from R2.

## Check the results without network access

Use Python 3.12 with NumPy 2.5.5 and PyArrow 26.0.1. Run these from the repository root with assertions enabled.

```bash
.venv/bin/python benchmarks/census/test_census.py -v
.venv/bin/python benchmarks/census/audit.py
```

The first command tests range planning, exact coverage, generation ordering, footer projection, checksum failure, mixed encodings, unused dictionary values, recovery, simulated arrival clocks and overlapping version windows. To include a local Wrangler simulation, prefix it with `ML_TEST_LOCAL_BINDING=1`. The second recomputes summaries from saved traces and checks that all required runs are present. Use `--partial` during an incomplete reproduction. With the private files available, add `--full` to rehash the source, Parquet, builder inputs and outputs, recheck the independent answers and repeat all six traffic estimates for 21,304 features. The offline audit does not recreate cloud or SQL timings.

## Partitioned directory

The optional [R2 directory experiment](../results/census/PARTITIONS.md)
uses the five original pinned Iceberg snapshots. The single-table Parquet
CLI and SQL grammar are unchanged. To recompute the tables offline, use
`.venv/bin/python benchmarks/census/part_audit.py --archive`. This includes
the local control comparisons. Run
`.venv/bin/python benchmarks/census/test_part_audit.py -v` for the
tampered-trace tests. The full audit also checks this archive.

The writer publishes immutable objects and finally the snapshot root. A
reader with the same table, snapshot, partition count and layout can use
it without the writer's process or the full list of files. ZeroLang folds
the posting lists and probes the masks. Python handles the catalog, file
metadata, transfers, limits and scheduling. Given the study's connected wire,
table, pinned snapshots and guest sessions, the adapter calls look like this.

```python
from ice_parts import Writer, DirectoryCache, PartitionReader

writer = Writer(wire, dictionary_guest, posting_guest, n=32, packed=True)
writer.restore(table, previous)  # omit for the initial build
writer(table, committed)         # or submit to Latest

cache = DirectoryCache.for_guest(page_guest, adaptive=True)  # 256 slots, still 4 MiB
reader = PartitionReader.open(other_wire, table, committed, cache,
                              n=32, packed=True)
selection = reader.lookup(case["key"])
result = selection.query(other_wire, sql_guest, committed, case)

# For the next commit, while that snapshot still lacks an index.
pending = reader.follow(updated_table, next_snapshot)
selection = pending.lookup(case["key"])
result = selection.query(other_wire, sql_guest, next_snapshot, case)
```

Here `case` is the checked COUNT and SUM fixture from the benchmark manifest.
Reuse one cache per guest, not one per lookup. Pin the root once per snapshot.
With `adaptive=True` the packed reader uses all 256 guest slots and starts
with the complete 4 MiB allowance for decoded pages. After a capacity
eviction it reserves half the same allowance for compressed pages. Clearing
the cache restores the starting policy. `DirectoryCache(PageCache(guest))`
reproduces the original 64-slot configuration.

For first-time catalog loads beyond 65,536 files, `writer(table, committed)`
groups file metadata on temporary disk before folding one partition at a
time. To force that path or set an explicit disk allowance use
`writer.bootstrap(table, committed, spill_limit=256 << 20, parent=workdir)`
on an empty writer. The default allowance is the staging budget, 256 MiB.
Files are indexed by stable digest prefix. A single oversized partition,
duplicate file, short write or invalid inventory stops publication. The
temporary inventory is removed on success and handled errors.

When charging a first lookup inclusive of its root, pass
`spent=[1, root_bytes]` to `lookup`. An over-budget selection raises
`CapacityError`. Never convert it to an empty SQL result. A missing ancestor,
ambiguous change or unsupported delete requires another verified plan.

For a new campaign use the private Iceberg setup below, including the
current resident and flat page roots and source list oracles. Keep the
original snapshots and run prefixes intact. Outputs under
`.build/census/partitions/` are exclusive. Resuming a partial run reuses its
completed trials. The two builds write immutable index objects. Replays
validate would-be outputs against the published digest and size with HEAD.

```bash
ML_TEST_LOCAL_BINDING=1 .venv/bin/python benchmarks/census/test_parts.py -v
.venv/bin/python benchmarks/census/part_build.py
.venv/bin/python benchmarks/census/part_reads.py
.venv/bin/python benchmarks/census/part_sql.py
.venv/bin/python benchmarks/census/part_build.py --packed
.venv/bin/python benchmarks/census/part_reads.py --packed
.venv/bin/python benchmarks/census/part_verify.py
.venv/bin/python benchmarks/census/part_pending.py
.venv/bin/python benchmarks/census/part_scale.py edge --remote
.venv/bin/python benchmarks/census/part_scale.py large --remote
.venv/bin/python benchmarks/census/part_cache.py
.venv/bin/python benchmarks/census/part_cache.py --mixed
.venv/bin/python benchmarks/census/part_cache.py --adaptive
.venv/bin/python benchmarks/census/part_boot.py
.venv/bin/python benchmarks/census/part_replay.py
.venv/bin/python benchmarks/census/part_traffic.py
.venv/bin/python benchmarks/census/part_locality.py
.venv/bin/python benchmarks/census/part_sql.py --packed
.venv/bin/python benchmarks/census/part_wait.py
```

The scale commands create synthetic **index** objects in a separate
content-addressed namespace. They never register fake Parquet files in the
catalog. Use `part_scale.py smoke` for a small local run. For the before and
after controls run `read_check.py` as below. Register the result directory
names with `part_audit.py --control read-check-…` and add `--repeat` on the
second one. The default audit refreshes the dashboard. Only use `--final`
for an entirely new results directory after all checks have passed.
The wait experiment starts from the previous writer checkpoint, uses HEAD
to confirm all outputs of a fresh rebuild, then times a separate client
from catalog pinning through the first cold SQL answer.

## Bounded index and read controls

Start with the [capacity report](../results/census/CAPACITY.md). The saved
traces include rejected experiments. Check the accepted paths without
a VM, private data, PyIceberg or cloud access from the repository root.

```bash
.venv/bin/python benchmarks/census/guard_audit.py --archive --check-fast
.venv/bin/python benchmarks/census/shared_audit.py --archive
.venv/bin/python benchmarks/census/test_shared_audit.py
```

For fresh trials, complete the [Iceberg setup](#private-iceberg-compaction)
and use its Python 3.12 environment and `PYTHONPATH`. Keep the local
Parquet inputs, the five snapshot plans with their uncompressed lists,
the offline Linux ARM64 guest and the same pinned SQL binaries. The
ELF check uses Capstone 5.0.9, Unicorn 2.1.4 and ZeroLang 0.17.0. Point
`--zero` at its verified CLI if it lives elsewhere. The guest has no R2
credentials. The local binding tests do not submit cloud storage requests.

```bash
bash benchmarks/movielens/pack.sh
container exec zerolang-parquet bash /scripts/census/guest.sh post-compile
PYTHONPATH=".tools/proof-python:$PYTHONPATH" .venv/bin/python benchmarks/census/cache_verify.py
ML_TEST_LOCAL_BINDING=1 .venv/bin/python -m unittest -v \
  test_cache test_iceberg test_capacity test_queue test_routes test_stage test_traffic test_census
.venv/bin/python benchmarks/census/read_check.py
```

`read_check.py` creates a new directory under `.build/census/guard/`.
It checks fresh, linked and individually moved inputs for length and
contents in the guest. It also reproduces the rejected directory rename
on disposable random bytes. The latter is diagnostic, excluded from SQL.
Then it times 160 rounds of six keys on each of two layouts. A separate
balanced trial runs three real SQL searches in each of 72 rounds, with
the original twice and the current reader once. Every arm re-reads the
Parquet ranges and must return the independently checked count and sum.
The script reports paired changes and exits nonzero on any regression
above both thresholds. See `comparison.json` for p95 and individual shifts.
Use an idle machine and retain noisy runs too.

The portable control in [read_reference.py](read_reference.py) preserves
the previous lookup, plan and SQL functions. Both paths release projected
bytes after both answers. Where available, [guard_baseline.py](guard_baseline.py)
compares the control with the original source copies and hashes. This
mechanism never rewrites the reference to match the new implementation.

### Optional private replay

Use a dedicated, already staged run and a fresh `.build/census/guard`
workspace. The network scripts need the existing private bucket and the
five original snapshots. They can create immutable index objects under
the run prefix. The table and its Parquet objects are read-only in this
phase. A fresh full SQL comparison transfers about 7 GB. Avoid running
other benchmarks simultaneously.

```bash
.venv/bin/python benchmarks/census/guard_private.py build
.venv/bin/python benchmarks/census/guard_private.py read
.venv/bin/python benchmarks/census/guard_queue.py
.venv/bin/python benchmarks/census/guard_load.py --tag repeat
.venv/bin/python benchmarks/census/guard_wire.py
.venv/bin/python benchmarks/census/guard_stage.py
.venv/bin/python benchmarks/census/guard_handoff.py
```

To measure the effect of a shared network on SQL separately, use the
commands below after the five paged indexes exist. The first trial
transferred 2.59 GB and each priority trial about 3.31 GB. They verify
existing outputs by digest and size with HEAD calls and issue no PUTs.

```bash
.venv/bin/python benchmarks/census/guard_shared.py
.venv/bin/python benchmarks/census/shared_audit.py
.venv/bin/python benchmarks/census/guard_shared.py --priority
.venv/bin/python benchmarks/census/shared_audit.py --priority
.venv/bin/python benchmarks/census/guard_shared.py --priority --repeat
.venv/bin/python benchmarks/census/shared_audit.py --priority --repeat
```

Each priority trial balances the same three conditions across all six
orders. The repeat changes the shuffle seed while keeping the limit fixed.
The live runner checks each answer and the rebuilt directory. The offline
audit checks that the search IDs, SQL order, bytes, groups and ranges
match and excludes any timed query that outlasted a writer from the
paired comparison. Keep the full trial including all slower observations.
The archive command recomputes statistics from both sets of raw timings.

For an opt-in shared-link limit, create a single `ReadPriority(during=2)`
from [ice_traffic.py](ice_traffic.py), pass `gate.wrap(writer_wire)` to
the writer and put the reader's active burst inside `with gate.reading():`.
Overlapping readers share a counter. Existing transfers finish and the
next background request waits for a slot. Releasing the last foreground
context restores the writer's original concurrency. A reader using its
own independent link has no reason to opt in. This is process-local.

- `guard_wire.py` checks ZeroDuck and DuckDB over a scan, the resident
  index and the paged index. Use `--fresh-inode` for the previous staging
  control or `--legacy` for the older process-per-page reader. The two
  engines share a single transfer within each pair. No query reuses
  previously fetched Parquet data.
- `guard_stage.py` needs local space for the original rewrites and scratch.
  It generates byte-identical files locally, uploads only the private index
  and replays the committed snapshot as the release signal.
  `guard_handoff.py` balances four A/B orderings. It verifies every
  would-be PUT against the immutable object with a real HEAD.
- [guard_scale.py](guard_scale.py) and [guard_routes.py](guard_routes.py)
  exercise synthetic scale locally and include a real-key cache test. They
  use actual ZeroLang processes. They do not read a petabyte of Parquet.
- Use [ice_pages.update](ice_pages.py) for admission and [ice_cache.reader](ice_cache.py)
  once per pinned snapshot, with a resident guest and a `PageCache`
  attached to a single `page_session()`. On eligible tables the writer
  chooses the resident representation first. Supply `force=True` for a
  deliberate comparison of paged reads on the same small input.
  A capacity rejection means the caller must choose another admissible
  plan or report the error. Never convert it into an empty result.
- The full historical archive also retains early timing runs, the
  interrupted disk-pressure trial and the rejected directory experiment.
  New comparisons use `read_check.py` and leave those records untouched.


## Input and staging

The input is the [CZ CELLxGENE collection](https://cellxgene.cziscience.com/collections/ae1420fe-6630-46ed-8b3d-cc6056a66467) for [Yao et al., Nature 2021](https://doi.org/10.1038/s41586-021-03500-8). The [Census](https://chanzuckerberg.github.io/cellxgene-census/) release is 2025-11-08, dataset `35081d47-99bf-4507-9541-735428df9a9f`. [fetch.py](fetch.py) retrieves the exact public H5AD and checks its size and SHA-256. See the [pinned layout](../results/census/layout.json). Only integer offsets and counts from the raw sparse matrix are used.

Use a separate checkout or output tree for a reproduction. Bulk data, raw data hashes used as object keys, credentials, R2 receipts and generated inputs belong in private working storage. Do not add source or derived Parquet objects to Git. Allow roughly 30 GB of free host storage and 17 GB on the benchmark volume before staging. For the offline [Apple Linux guest](../vm/README.md), keep the original read-only mounts and the DuckDB CLI at `/store/parquet/duckdb`. These runs use four logical CPUs, with 5 GiB across the guest container. The guest is isolated from the network. A job using local disk temporarily stages and hashes another 7.13 GB of decoded keys and removes only its own temporary copy on exit.

```bash
export CENSUS_RESULTS="$PWD/.build/census/reproduction"
export ML_RESULTS="$PWD/.build/ml32/census-dashboard"
mkdir -p "$CENSUS_RESULTS" "$ML_RESULTS" .build/vm-input .build/runtime-bin
# Only preparation requires h5py 3.16.0. This checkout keeps it out of
# the base project environment. Skip the install if it is already present.
export PYTHONPATH="$PWD/.build/census/python${PYTHONPATH:+:$PYTHONPATH}"
.venv/bin/python -c 'import h5py; assert h5py.__version__ == "3.16.0"' || \
  uv pip install --python .venv/bin/python --target .build/census/python --no-deps h5py==3.16.0
.venv/bin/python benchmarks/census/fetch.py
.venv/bin/python benchmarks/census/prepare_matrix.py
.venv/bin/python benchmarks/census/planning.py
bash tests/sql/layout.sh
cp .build/zeroduck-shared .build/runtime-bin/sql-compact
bash benchmarks/movielens/pack.sh
bash engine/index/snappy-source.sh > .build/census/ingest-snappy.hex
.tools/zero pack --file .build/census/ingest-snappy.hex \
  --out .build/vm-input/census/ingest-snappy --executable
container exec zerolang-parquet bash /scripts/census/guest.sh tools
container exec zerolang-parquet bash /scripts/census/guest.sh compressed
container exec zerolang-parquet bash /scripts/census/guest.sh compile
.venv/bin/python benchmarks/census/snappy_check.py
container exec zerolang-parquet bash /scripts/census/guest.sh stage
.venv/bin/python benchmarks/census/writer.py 00-initial all 4 0 1
.venv/bin/python benchmarks/census/native.py
bash benchmarks/census/replay.sh first
.venv/bin/python benchmarks/census/remote.py smoke
```

The initial build verifies every ZeroLang membership vector against the independently generated sorted key lists. [guest.sh](guest.sh) pins the original reader, both builders, mutable directory and DuckDB. It refuses to use a mismatched image. The local smoke test runs projections with the same guest and checks the selective and new-only results without cloud requests. `remote.py local` can also rehearse all ten data paths.

## Optional private R2 measurements

Use an empty, **private** test bucket with a name beginning with `zeroduck-`. These commands transfer real data and may incur storage and operation charges. Wrangler 4.177.0 must already be available in the local npm cache and signed in. Only the host uses its own Wrangler session. The local bridge has a temporary session key, immutable content-addressed PUTs and conditional GETs under `census-v1/`. Nothing is deployed to a public URL. The live path refuses to fall back to disk. The admission step independently downloads one object via the separate Wrangler CLI and checks the bytes.

```bash
# Set ZERODUCK_R2_BUCKET to the dedicated private test bucket first.
export WRANGLER_SEND_METRICS=false
for mode in data put-raw put-zstd get-raw get-zstd; do
  .venv/bin/python benchmarks/census/storage.py "$mode" || exit 1
done
.venv/bin/python benchmarks/census/remote.py r2
.venv/bin/python benchmarks/census/pipeline.py smoke
.venv/bin/python benchmarks/census/packs.py
.venv/bin/python benchmarks/census/pipeline.py capture
.venv/bin/python benchmarks/census/pipeline.py backfill
bash benchmarks/census/replay.sh repeat
.venv/bin/python benchmarks/census/pipeline.py dict-smoke
.venv/bin/python benchmarks/census/pipeline.py dictionary
.venv/bin/python benchmarks/census/train.py
.venv/bin/python benchmarks/census/interruption.py
.venv/bin/python benchmarks/census/paired.py
bash benchmarks/census/replay.sh large
.venv/bin/python benchmarks/census/rolling.py smoke
.venv/bin/python benchmarks/census/rolling.py run
.venv/bin/python benchmarks/census/producer.py
.venv/bin/python benchmarks/census/pipeline.py encoder
.venv/bin/python benchmarks/census/rolling.py run --period 10 --compare-producer
.venv/bin/python benchmarks/census/rolling.py run --period 5 --encoder
# Add --period 2 --encoder only if the five-second median is under two seconds.
.venv/bin/python benchmarks/census/pipeline.py closed
.venv/bin/python benchmarks/census/pipeline.py stream
.venv/bin/python benchmarks/census/exposure.py
.venv/bin/python benchmarks/census/bulk.py 10
# For this replication 4 jobs were late. Use 5 instead if all 12 are on time.
.venv/bin/python benchmarks/census/bulk.py 20
.venv/bin/python benchmarks/census/stream_pairs.py
.venv/bin/python benchmarks/census/compaction.py prepare
.venv/bin/python benchmarks/census/compaction.py smoke
.venv/bin/python benchmarks/census/compaction.py run
.venv/bin/python benchmarks/census/audit.py --full --publish
```

Keep private credentials out of the guest and command line. No bucket configuration changes are required here. Object publication assumes cold immutable destinations. Reusing a bucket containing those index keys can issue conditional failures and invalidate the timing. A failed query can resume from a private checkpoint of completed queries. The byte counters cover responses delivered to the adapter, including reported partial bodies. They exclude framing, handshakes and unknown bytes consumed upstream on retry. No bandwidth or request values here are an invoice.

## Private Iceberg compaction

[Results and scope](../results/census/ICEBERG.md) · [Plan](../../CENSUS-PLAN.md#iceberg-compaction-on-private-r2) · [Dashboard source](../movielens/index.html)

The optional study uses a real unpartitioned Iceberg v2 table named `zeroduck.cells`. The table metadata JSON, Avro manifest lists and manifests, Parquet data, catalog pointer and index segments are stored on private R2. The [catalog adapter](ice_catalog.py) uses PyIceberg's metastore transaction checks with a conditional R2 write for the pointer. It implements one table. The experiment needs neither a managed catalog nor S3 credentials in the SQL guest. It uses the existing loopback Wrangler bridge and never deploys a Worker.

**Read the existing table.** From the repository root, use the same private `ZERODUCK_R2_BUCKET` and Wrangler login as the writer. The local file `.build/census/iceberg/run` identifies the private prefix. Keep it with the private receipts. The command below loads the remote metadata, verifies the live file set against PyIceberg's scan plan and prints counts. Keep the separate install directory on the Python path for every Iceberg command.

```bash
export PYTHONPATH="$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/movielens:$PWD/benchmarks/census"
export PYICEBERG_MAX_WORKERS=6 WRANGLER_SEND_METRICS=false
.venv/bin/python benchmarks/census/ice_study.py verify
```

**Reproduce in a separate checkout.** First complete the staging recipe, compile the existing guest, and upload the 107 public-data objects with `storage.py data` to a dedicated private test bucket. Leave the original table and run directory intact. Use Python 3.12, PyArrow 26.0.1 and the pinned PyIceberg version. Its internal file-rewrite API may change between versions. Set the exports above. The commands below retain every snapshot. Allow about 7.3 GB of extra R2 storage beyond the original data, requests and network transfer for four full rewrites, verification and controls. Each session opens its own temporary binding.

```bash
uv pip install --python .venv/bin/python --target .build/census/iceberg-site 'pyiceberg==0.12.0'
container exec zerolang-parquet bash /scripts/census/guest.sh ice-compile
ML_TEST_LOCAL_BINDING=1 .venv/bin/python benchmarks/census/test_iceberg.py -v
for action in register seed seed-check; do
  .venv/bin/python benchmarks/census/ice_study.py "$action" || exit 1
done
for job in 1 2 3 4; do
  .venv/bin/python benchmarks/census/ice_rewrite.py "$job" || exit 1
  .venv/bin/python benchmarks/census/ice_trial.py "$job" || exit 1
  .venv/bin/python benchmarks/census/ice_audit.py || exit 1
done
.venv/bin/python benchmarks/census/ice_replay.py
.venv/bin/python benchmarks/census/ice_sql.py
.venv/bin/python benchmarks/census/ice_population.py
.venv/bin/python benchmarks/census/ice_audit.py --final
```

Use a fresh `CENSUS_RESULTS` as in the staging recipe. The collector refuses to overwrite a completed trace. To verify the saved study on a separate machine with only the baseline Python dependencies, use `.venv/bin/python benchmarks/census/audit.py`. This recomputes summaries without opening the bucket. Use `audit.py --publish` on a complete set of study traces to regenerate dashboard data. The overall result and the two optional controls are separate from the live commit clocks.

### What runs where

* [Compactor](ice_rewrite.py) reads immutable R2 files, recombines all three columns into larger cell-aligned groups, decodes each new file to compare every row and uploads it. It computes group reference hashes for later validation. The [commit process](ice_trial.py) registers these files and retires the old files in one snapshot. PyIceberg 0.12 handles Avro and metadata updates. A small adapter uses its file-replacement accounting with Iceberg’s `replace` operation after the row-preserving checks.
* [Index writer](ice_index.py) polls for a new current metadata location, follows the snapshot ancestry and reads added and removed entries. No changed file list or membership comes from the compactor. The writer checks the new files’ identities, split offsets, encoded column and dictionary eligibility, then streams compressed dictionary pages to four ZeroLang workers. It writes one index segment per file and a complete snapshot manifest last. Coverage is valid only for that table, schema, version and file set.
* [Reader](ice_read.py) discovers the table and the index independently, retains verified unchanged lists and loads replacement segments into a separate ZeroLang directory. The first completed lookup sets the visibility time. Afterwards six lookup masks and every membership digest are checked. All observers share the host and the Wrangler connection. They get a common start signal before commit. They receive no commit result from the writer.
* [Query check](ice_sql.py) reads physical Parquet ranges from R2 using the same filtering logic as the earlier study, with eight concurrent requests. The lag case pins the current snapshot and scans every uncovered replacement. Both SQL binaries use the same staged projection. The immutable legacy Parquet files have names and the new ones also have numeric field IDs. The adapter verifies Iceberg's name mapping, then adds the three IDs only to legacy projection footers that exactly match the known schema. Conflicting and partial IDs are rejected. The data pages, offsets and stored files stay unchanged.
* [Concurrency controls](ice_replay.py) fetch the same dictionaries in alternating order and verify the exact compressed segment identities and index manifest in memory without republishing. [Population estimates](ice_population.py) use the already downloaded lists, column offsets and original counts. This offline step computes range plans for every present feature, checks source digests and compares predicted bytes and request counts to all seven R2 query cases. Keep the private `plans` directory for this step. Its contents never feed the timed writer or reader. Recompute with `.venv/bin/python benchmarks/census/ice_population.py --verify`.

The [storage bridge](ice_bridge.mjs) allows read-only access to the existing content-addressed corpus and limits new objects to one run prefix. It supports conditional creation, conditional updates of the table pointer and version-bound ranges. No listing or delete route is exposed. Failed experiments can leave unreferenced immutable objects. Unsupported delete files, key types or layouts stop this experiment. The default SQL CLI still consumes Parquet.

## Local change-size experiment

The three [compaction.py](compaction.py) commands above run locally. They need the staged data, reference vectors, guest images and precomputed [producer dictionaries](producer.py). They make no object-store requests. Run them with a fresh results directory containing the same prepared layout. The full audit and dashboard publication also use the existing measurements.

1. `prepare` reconstructs two smaller Parquet inputs for each preserved output file. It compares the compressed bodies, schema, row counts and offsets to the pinned files and saves a private record of the verified mapping.
2. `smoke` runs all three methods on the smallest change. `run` balances their order across six rounds and six sizes and saves [scale-local.json](../results/census/scale-local.json). It refuses to overwrite a completed measurement.
3. `audit.py --full` also reconstructs the maps and checks each location and membership against the reference. The [measurement notes](../results/census/README.md#how-update-time-scales-with-the-change) explain the time boundaries.

## Timing boundaries

- [prepare_matrix.py](prepare_matrix.py) preserves input order and never splits a cell between groups. The source establishes independent per-feature counts, sums, presence, expected byte lengths and hashes. Each Parquet group is read back and compared with its original arrays. Deterministic features come from the 1st, 10th, 50th and 90th percentiles of **groups touched**, with a fixed hash tiebreak, one new-only key and an absent control.
- [bench.c](bench.c) is a transport and timer. ZeroLang sorts the input, emits membership, installs the lists, checks versioned lookups and executes ZeroDuck SQL. Four writers share the same CPU set as the reader trials. Each shard holds up to 256 group slots. The 14 shards work on a single guest. The guest measures resident DuckDB and a fresh ZeroDuck process. Reported SQL comparisons include parsing and planning.
- [writer.py](writer.py) timestamps the start, decoded input ready, vector built, installed and local write returned, all in guest monotonic nanoseconds. The timestamp is taken before final fsync, integrity comparison and process teardown. Installation delay starts at scheduled availability. Periodic runs use the larger of the observation window and last completion for throughput. All repeated versions are charged. Their row counts never increase the table size. The compressed-equivalent rate does not imply that many bytes crossed the network.
- [remote.py](remote.py) uses verified original page bytes, pinned footers and fresh projection files. Both paths receive the same requested columns. With an index, only matching or uncovered groups are retained. Adjacent ranges can be joined over gaps of at most 8 KiB up to 8 MiB total. At most four requests run concurrently. The charge starts before lookup and ends when SQL has returned its checked count and sum. Object identification, metadata, precomputed reference hashes, snapshot installation and recovery are separate.
- [pipeline.py](pipeline.py) starts a clock after private source verification, guest warmup and transport startup. It includes metadata reads for the remote paths. One file of prefetch overlaps local work. A locally verified file can become useful before the new manifest is durable. The final manifest is withheld until all its segments have been acknowledged. An extra HEAD confirms that no new root was accessible before the final PUT. Recovery downloads and hashes every referenced object independently.
- [dictionary.py](dictionary.py) requires the source to be immutable and the writer metadata to be trusted. It checks [Parquet encoding statistics](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift) for every key chunk. A mixed file or absent statistics take the full-key path. The [dictionary payload is PLAIN before compression](https://parquet.apache.org/docs/file-format/data-pages/encodings/). For eligible files the transport supplies those exact compressed bytes as required INT32 pages in a temporary one-column projection. ZeroLang handles Snappy and key extraction. An unused dictionary entry can only introduce an extra candidate. This study additionally requires byte equality to the exact lists. The original SQL runs on original data pages.
- [train.py](train.py) reuses the immutable data and the same preparation for two cadences. It holds publication order, checks the lookup mask after each file, includes all committed groups in the snapshot even if the index is late and downloads every resulting version. [interruption.py](interruption.py) checks conservative behavior with superseded slots and partially restored masks. There is no external Iceberg catalog, multiwriter pointer or background service here.
- [rolling.py](rolling.py) changes the requested version only for a replacement partition. It keeps 26 files fixed and rotates three different 27-file slices. Four blocks of 12 real R2 index updates run with queries off, on, on and off. In the loaded blocks a second guest process executes one local SQL read halfway through installation for each specified snapshot. All four SQL arms rotate evenly across the slices. Jobs queue against fixed deadlines, but queries trigger at a work milestone. This does not simulate an independent client arrival process.
- [producer.py](producer.py) simulates an encoder handing off unsorted dictionary values. The fixture uses the physical dictionaries and PyArrow's Snappy decoder. Its preparation and staging are measured separately. The original ZeroLang ingestion process handles raw INT32 inputs. [closed.py](closed.py) instead starts from local Parquet, hashes the entire file inside the timer and forwards compressed bytes. A file with ineligible encoding statistics takes the full-file reader. Only ZeroLang decodes the dictionaries in the two closed-file paths.
- [snappy_check.py](snappy_check.py) compares the packed image to the two pinned ZeroLang sources and checks all internal and relocated branch destinations of the reused decoder. It exercises the new protocol against NumPy with Arrow-generated and hand-encoded blocks. A guest-side file comparison prevents duplex console buffering from blocking large results.
- [bulk.py](bulk.py) repeats a full 3.65 GB logical replacement on a fixed clock while reading the actual files every time. At file 40, each job releases a SQL request against its own version. File contents are reused. Manifests and index segments are new and privately verified. The byte model integrates physical ranges over each scheduled window and invalidates all changed coverage at the next arrival. A late job can contribute zero useful coverage to its window. [stream_pairs.py](stream_pairs.py) measures the change in local and remote processing speed in matched pairs through checked installation, without new uploads.

The existing [dashboard](../movielens/index.html) reads the compact summary under `census` without exposing raw data or the private R2 endpoint. Use `python3 benchmarks/movielens/live.py --export .build/ml32/report.html` for a self-contained copy.

Open **How indexes work** (`#indexes`) in the live or exported dashboard. A small example separates the Parquet rows, each group’s sorted IDs and the manifest pointing to compressed batches. Switch between **Building**, **One updated** and **Both updated** to compare two readers of one Iceberg snapshot. This [multi-node design](../../INDEX-SCALE.md#how-readers-find-the-index) is illustrative.

Expand **Replay the measured 3.65 GB update** for the single-host trial. Select a feature, simulate a restart, or expand **Trace one row group** to follow the decision through the planned HTTP byte range. The replay uses recorded file verification and R2 publication times, estimates data reads from Parquet offsets and makes no requests to R2.

Under **Update speed** (`#throughput`), select a size and switch between elapsed seconds and effective MB/s. **Try three kinds of compaction** (`#scaleCompaction`) shows how the same file changes can require different work.
