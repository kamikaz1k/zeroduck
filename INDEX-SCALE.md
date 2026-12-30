# Serving selective reads from a petabyte of Parquet

**Selective reads at supported file sizes.** The
[1.009 PB model](benchmarks/results/remote_stream/README.md#a-logical-petabyte-with-80-mb-files)
repeats three 80.71 MB Parquet files across 12.5 million ordinals.
Reading 64 matching groups required 10 index GETs for neighboring
files and 121 for scattered files. Each query retrieved all 64 data
ranges from R2 even when they belonged to the same physical object.
Only three feature values occur in the sample. Its 254 MB index
provides no estimate for high-cardinality data.
The [complete planning pass](benchmarks/results/remote_stream/README.md#cost-of-planning-every-group)
visited 175 million groups in 28 min 16 s with a driver peak of 32.8 MiB.
It requested every index page once. All data reads were blocked.

**Dense SQL test.** The [paged R2 reader](benchmarks/results/remote_stream/README.md)
processed all 1,953,125 logical files in the first layout below. It read
43.18 MB of actual index pages and reused 39 tiny Parquet objects.
The query driver reached its 33.4 MiB high-water mark by file 4,096.
The [memory map](engine/MEMORY.md#remote-index-to-streaming-sql) explains
the fixed windows. A physical 512 MB file exceeds the current research
adapter's 98 MB limit. The experiment scales the count independently.
The existing compatibility publisher enumerates at most 4,096 physical
files. Readers need a trusted, prebuilt receipt. A separate synthetic
writer placed 4,097 distinct Parquet objects and their directory on
R2 to test the physical file path without reuse. Every group count in
the 1,048,833-row answer matched a full DuckDB scan.

The [bounded TPC-H plan](TPCH-PB-PLAN.md) uses
a small physical sample and sparse address ranges. Read the [local results](benchmarks/results/tpch/README.md)
separately from this earlier sizing work.

**Prototype measurements and deployment proposal.** The largest complete
Parquet reads here are GB-scale. The multi-million-file experiments
measure index work on synthetic descriptions. The dense test also
executes SQL over every occurrence of its small sample. See the
[five goals](CENSUS-PLAN.md#next-goals)
and [protocol](INDEX-PROTOCOL.md).

## Which layout fits?

Think of a file description as an address, object size, row count and
list of row group offsets. A short filename with four offsets is cheaper
than a long URL with dozens. A byte of Parquet says little about how
many offsets the reader and writer need.

| Layout at 1 decimal PB | Approx. files | Approx. row groups | Initial temporary inventory | One directory of file lists |
| --- | ---: | ---: | ---: | ---: |
| [512 MB files, four groups each](benchmarks/results/census/change-large.json) | 1.95 M | 7.81 M | 254 MB measured | 4.30 MB measured |
| [Repeat the real 81-file input](benchmarks/results/census/shape-r2.json) | 22.21 M | 708.63 M | 9.12 GB projected | ≥243.59 MB fully indexed |
| [Repeat the 45-file replacement](benchmarks/results/census/shape-r2.json) | 12.49 M | 399.38 M | 5.46 GB projected | ≥137.29 MB fully indexed |

For the last two rows multiply observed files, groups and actual spill
by 10¹⁵ divided by the observed Parquet byte count. Round counts upward.
A [file list](INDEX-PROTOCOL.md#independent-size-checks) covers at most 64
file slices. A fully indexed list comes from one stripe of at most 256
groups. Multiply the larger of those rounded-up packet counts by the
minimum 88 bytes per packet. That deliberately omits routing, separators
and pack locations. Even the 45-file layout's file-count bound alone
would require 17.17 MB, over the 16 MB flat limit.

The [largest synthetic build](benchmarks/results/census/regional-quad.json) used
7,812,500 file descriptions and 31,250,000 groups. At the *compacted R2*
density above, its file count corresponds to **626 TB** while its group
count corresponds to only **78.2 TB**. Those are comparisons of counts.
Varying either file size or row group size changes the comparison.
The synthetic groups also contain fewer distinct keys than the real data,
so the test does not establish a supported table size for the R2 corpus.

The defaults are independent.

- **Initial work.** The first build spills up to 256 MiB by default.
  Repeating the two observed layouts fills this after roughly 29 or 49 TB.
  Extra temporary space can cover this particular expense. The writer
  still checks each partition as it is grouped.
- **Directory.** A single header for the entire table is optional. A
  [split writer](INDEX-PROTOCOL.md#split-headers-and-immutable-versions)
  creates a small map of immutable headers that readers can fetch
  selectively. At 1 PB in the compacted layout, full indexing would need
  at least nine pieces even at the theoretical minimum. This says nothing
  about whether the global root, individual partitions or a particular
  query will fit. Real workloads may need many more pieces.
- **Catch-up.** Each side of a change can hold up to 65,536 files and
  1,048,576 groups. The history walk charges intermediate work too.
  A full-table compaction at the projected scale would exceed this
  bound. A sequence of independently committed smaller rewrites can
  provide intermediate checkpoints. A large atomic rewrite needs a
  streamed change protocol before it can be served incrementally.
- **Query.** Index discovery and planning get 512 logical reads and
  32 MiB. A search also has a 16 MB cap on selected decoded regional
  headers and a separate 16 MB cap on decoded list packets. Native
  payload planning has independent limits of 8 MiB per extent, 4,096
  data requests and 8 GiB in total. Refusal cannot mean zero matches.

### What matters for one node

A single reader can handle a narrow search on a table much larger than
RAM when it can keep the chosen file locations and projected ranges
small. More compute on that node cannot rescue a request budget consumed
by remote reads. At [3.91 million descriptions](benchmarks/results/census/PROTOCOL.md#scaling-the-same-change),
1,024 hits within one or eight partitions qualified. A single hit in
each of 1,024 partitions did not. Replacing one file in every region
even pushed the previously successful 512-hit search over budget.

With [7.81 million descriptions](benchmarks/results/census/PROTOCOL.md#what-fits-at-781-million-files),
the split version completed 2,048 matches in eight partitions. A lookup
with 512 hits across 512 regions exceeded the 16 MB decoded header
allowance. A smaller search covering 128 regions took 333 cold reads
before a broad update and all 512 afterwards. That update changed just
one file per region, about 0.0066% of the inventory. It generated
1.27 GB of local index traffic. This is the scaling risk to measure on
a representative change stream before projecting from bytes of Parquet.

For planning, separately count the regions changed per commit, empty-cache
readers per version and regions touched per search. In the [R2 layout
comparison](benchmarks/results/census/PROTOCOL.md#do-independent-headers-save-traffic),
splitting saved 49% of traffic for eight localized replacements but
increased cold scattered reads by 6%. With eight scattered replacements,
the same figures were 11% saved and 15% extra. In this sample five cold
searches consumed the latter saving. The first search and subsequent
searches on a warm reader have different costs. Keep the original
directory when it fits and update savings are unlikely to pay off.
Use the split experiment to test larger inventories or localized changes.
Neither layout distributes a single query across machines.

## Can one node keep up with changes?

Three measurements answer different questions. The [fresh 3.60 GB
rewrite](benchmarks/results/census/PROTOCOL.md#2-stage-during-compaction)
took 526.50 s through commit. Two readers then verified an indexed lookup
1.997 s after commit. A [separate back-to-back
test](benchmarks/results/census/PROTOCOL.md#does-the-2-result-hold-under-continuous-load)
rebuilt the index from files already on R2 with four workers. At 52.06
groups/s the average service time per 1,439-group job was 27.64 s. This
includes local publication and probes. It excludes the initial upload
and durable publication to R2.

A [second uninterrupted comparison](benchmarks/results/census/PROTOCOL.md#did-the-shared-queue-win-under-continuous-load)
later measured 97.46 groups/s fixed and 104.61 groups/s shared, equivalent
to 14.76 and 13.76 seconds per build. The same fixed schedule had taken
27.64 seconds in the original comparison. Use that slower observation in
the table below to illustrate capacity planning. Even the faster run would
build a backlog with one new job every ten seconds. The choice between
fixed and shared queues mattered less here than variation between runs.

| New 3.60 GB job every | Output rate needed | Fresh rewrite time ÷ interval | Independent build time ÷ interval |
| --- | ---: | ---: | ---: |
| 60 s | 60.1 MB/s | 8.77× | 0.46× |
| 30 s | 120.1 MB/s | 17.55× | 0.92× |
| 10 s | 360.3 MB/s | 52.65× | 2.76× |

Values above one mean that one serial stream of those jobs would fall
behind at the observed speed. A 30 s cadence gives the independent
builder about 2.36 seconds of headroom on average, before accounting
for stragglers or durable publication. A ten-second cadence needs at least
2.76× the measured build throughput. These are capacity estimates from
one producer run and a short load test. They assume constant-sized work
and no coalescing. They cannot determine how many machines to provision.

A table's total size determines directory and bootstrap costs. In steady
state, capacity depends on the **rate and placement of changes**, the
amount of still-live history a reader must inspect, and which files a
query touches. The earlier single-node tests below measure those concerns
separately. The remote setup shares one host and connection.

## Scattered reads

**Small file lists, 28 December.** The optional [companion directory](INDEX-PROTOCOL.md#from-partitions-to-small-file-lists)
now handles the scattered case below. In three [cold R2 trials](benchmarks/results/census/lists-embedded.json)
it opened 32,693 descriptions for 512 hits across 512 partitions.
The lookup used 5,786,449 bytes and exactly 512 GETs including root
discovery. Localized matches kept the original route. Broad lookups can
still exceed the selection budget. The table size here is synthetic, with
real index metadata and network operations. No petabyte data scan occurred.

**Earlier directory study, 28 December.** The [bounded reader](benchmarks/results/census/CAPACITY.md)
now also supports an optional [partitioned index directory](benchmarks/results/census/PARTITIONS.md).
A query starts with a pinned snapshot and a root of 11,646 bytes for the
packed 32-way layout on the latest real snapshot. It loads only candidate
directories, which carry file identities and offsets. This removes the full
file list from the current reader's startup path. The PyIceberg catalog and
the writer's initial inventory remain separate costs. Beyond 65,536
files the first build groups unordered manifest entries on temporary
disk. The test with 1,953,125 synthetic files needed 254 MB of spill
space. A single large incremental change still uses memory for its
changed file descriptors. A lagged reader
walks the changed manifests once per new target, then searches unchanged
files and scans uncovered replacements. Reading an entire affected region
can dominate the latency saved by smaller metadata.

The data are sparse, yet 77.6% of present features touched all active
partitions in the real table. Monitor **candidate partitions per key**,
matching groups, cold R2 requests, extra bytes from merging requests, and
files awaiting coverage. A high hit rate across partitions can erase the
benefit of splitting the directory even when most rows will be filtered
out during SQL.

The real matched pair held the number of row groups and data requests
fixed at four. Spreading them across four index partitions instead of one
doubled cold index GETs from 8 to 16. Warm SQL medians stayed within 9 ms
for both engines. At the scale of 1,953,125 synthetic files, a query with
512 positive groups across 8 partitions passed. The same count across
all 512 exceeded the candidate file limit. The reader stopped before
loading any child directories. This was the limit of the whole-partition
path, even for a result that should fit on a single node.

Keep a single query node when the *candidate set* is small. Distribute construction,
refresh, and potentially the index itself. A query node should need only a table
snapshot ID, a small routing directory and the relevant postings. A posting
identifies one place to look for a key. Reading a file list proportional to the
size of the table for every lookup defeats the design even if the list fits in RAM.

## Size the work a query can afford

Use decimal units throughout. With 512 MB objects, 1 PB contains 1,953,125
objects. At four row groups per object there are about 7.81 million groups.
Here is what uniformly sized objects would cost before any projection or
row-group skipping. All rates here are scenarios.

| Fraction of files left | Approximate files | Whole-file payload | Payload alone at 1 GB/s |
|---:|---:|---:|---:|
| 1% | 19,531 | 10 TB | 2 h 47 min |
| 0.01% | 195 | 100 GB | 100 s |
| 0.0001% | 2 | 1 GB | 1 s |
| Two files, 4 MB of ranges each | 2 | 8 MB | 8 ms |

Even a 99.99% reduction can leave a distributed scan. Work backwards from the
latency budget. For example, a 100 ms API at 1 GB/s can transfer at most 100 MB
before spending time on anything else. If two dependent requests consume 10 ms
each, there is at most 80 MB left at that rate before CPU and queuing. A
single uncached remote lookup with a 10 ms round trip cannot deliver a 1 ms
response. That class of service needs hot results or covering data nearby.

Treat the following as a capacity check, not a latency prediction. For a
stage with B bytes in R independent requests, C available requests in flight,
round trip L and aggregate goodput W, both B/W and ceil(R/C) × L matter.
Use the larger as an optimistic floor under these assumptions. Add dependent
stages, including snapshot resolution, index lookup, footer discovery, data
and any deletes. Cache hits, bandwidth sharing, retries, long tails, queuing
and request charges require separate measurement.

* At 1 GB/s and 10 ms with 32 slots, avoiding a 10 ms dependency is worth
  up to 10 MB. For a saturated batch, a rough bandwidth-delay share is
  312.5 KB per slot. Neither number is a universal range merge threshold.
* Fetching 10,000 disjoint 4 KB ranges is only 40 MB, but requires at least
  313 waves or 3.13 s under that model. If 100 coalesced ranges total 100 MB,
  the corresponding floor falls to 100 ms. Paying for extra bytes can help.
* A 1 ms CPU improvement on a 100 ms critical path gives at most 1.01×.
  A further 1 ms to remove a dependent 10 ms fetch can be a good trade.
  Watch CPU at high request rates, where it can still limit throughput.

Even a 2× reader speedup can disappear behind the network. With no overlap,
halving 50 ms of CPU while keeping 200 ms of remote work gives 250/225,
or 1.11× end to end. Reducing the remote part to 20 ms as well gives
250/45, or 5.56×. With full overlap the first change may save nothing.
The second comparison credits a change in I/O. Measure equal access to
the same index before giving any of that gain to a reader.

[Amazon S3's performance guidance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance-guidelines.html)
covers parallel byte-range requests and same-region placement. The stage
assumptions above are illustrative, independent of any provider SLA.

## What changes between this experiment and a lake

| Responsibility | Local experiment | Proposed design at lake scale |
|---|---|---|
| Snapshot | Verified list of immutable paths and versions | Pin one table UUID, snapshot and schema. Retrieve changed files from committed metadata. Never list a bucket per query. |
| Static membership | A key maps to a fixed mask over at most 256 units | Partition the index by field ID and key hash for equality. Use ordered ranges for interval predicates. Store compressed lists of stable file IDs with local group numbers. |
| Fresh changes | One validated vector per changed file. The live probe checks each supplied version. | Invert small batches as they arrive. Publish searchable changes and a coverage record together. Keep a bounded set of recent batches and merge per shard in the background. |
| Query routing | The driver knows every path | Ask only the relevant shards. Intersect postings with snapshot liveness and partition constraints. Resolve only selected IDs to paths and ranges. |
| Read path | Warm local Parquet with the full predicate reapplied | Cache index blocks, footer offsets and summaries near compute. Coalesce column ranges. Limit concurrency, bytes and queue time per query. |
| Broad requests | Same node, all surviving files | Use a scan, a covering projection, or asynchronous distributed execution when the predicted work exceeds the node budget. |

The file directory built for this experiment is useful for measuring **one
change**. It is bounded to 256 slots and 131,072 signed INT32 keys per file.
Its query cost grows with the number of live files supplied. Splitting two
million files into about 7,630 such directories and asking all of them per
lookup would still scale linearly. Treat this as a possible recent window or
shard-local primitive only. A file ID must remain unique across compaction,
rollback and retention, with an explicit generation on reuse.

A single dense bitmap over 1,953,125 files takes 244,141 bytes **per key**.
One million distinct keys would take about 244 GB, even if each hits two
files. Two 32-bit file IDs per key instead cost 8 MB of list payload before
keys, offsets, versions and dictionaries. Use a compressed sparse list for
small sets and dense blocks only where warranted. Skew changes these numbers.
A common key can fill every partition. Detect this from cardinality and
estimated bytes, then bypass the point path, split hot shards or serve
precomputed projections under a separate freshness contract. Millions of
independent per-file Bloom tests would have the same discovery problem.

Also estimate how many postings must be built. At 100 compressed bytes
per row a 1 PB table has ten trillion rows. If every row carries a
different 64-bit key, even a compact 8-byte key plus 4-byte location per
row would take 120 TB before compression, routing tables, retained
versions and replication. That is a very different workload from the
repeated movie IDs here. Measure distinct (key, group) pairs per incoming
byte, including skew and nulls. Choose the coarsest entry that still keeps
the projected reads inside budget. If ordered data already prunes a
predicate well, the existing file statistics may be sufficient.

### Sparse rows can still require a broad scan

Imagine a key with only 1,000 matches in the entire petabyte. If its hits
fall independently and uniformly across F files, the expected file count
is F × (1 − (1 − 1/F)¹⁰⁰⁰). With about two million files that is almost
1,000 files. Even perfect membership then leaves about 4 GB if each hit
requires 4 MB of projected data. Under the example budget, only 25 of
those files fit in 100 ms before request overhead. The index could be
instantaneous and still miss the target.

For those lookups, change how many places hold the requested data. Sort
or cluster by a common predicate, retrieve smaller aligned ranges or
keep a second projection with the frequently requested values next to
the key. A count or sum with a fixed grouping can instead use maintained
aggregates if the update contract supports corrections. These options
all spend write time or storage. Keep full scans for workloads where
most rows must contribute.

On MovieLens, putting movies together reduced the median unindexed
DuckDB lookup across the five bands to 3.66 ms. But looking up users
rose from 3.77 to 32.71 ms, and the sorted copy used 46% more space.
Two full orderings would occupy about 2.46× the original size in this
example. Compare that cost with a narrow projection or a small posting
list before operating a second full copy.

### A measured large change

The [CELLxGENE trial](benchmarks/results/census/README.md) confirms that the
distribution of matches matters more than the word “sparse.” In source order
57.8% of present features touched at least 90% of groups. A selective
lookup used 85.2 MB, a lookup sampled by frequency would average 4.76 GB,
and a full scan cost 4.78 GB. For a workload like this, a membership index
primarily helps less common features.

For the 3.65 GB job, 153.37 MB of uncompressed memberships became 20.63 MB
in six compressed batches and a new root. At exactly the same ratios a
decimal petabyte would imply approximately 42 TB of resident memberships
or 5.66 TB of stored batches for a single key column. These are sizing
illustrations. Neither cardinality nor compression is invariant with layout
or scale. The prototype probes every local shard. A petabyte deployment
would need a much smaller routing directory and a budget for the segments
retrieved for each query.

The [repeated changes](benchmarks/results/census/README.md#repeated-365-gb-jobs)
met 12 of 12 twenty-second deadlines on the shared host, 8 of 12 at ten
seconds. That is 182 and 365 MB/s of equivalent Parquet input. Just
uploading data from the laptop averaged about 23 MB/s in initial admission.
These update rates are useful only where the files are already accessible
to the producer or written next to the indexer. They do not measure end-to-end
ingestion over this network. For selective reads, installing verified
per-file coverage while waiting for the complete root saved a modeled
52–54% of transfer bytes across the two schedules. Preserve that behavior
when distributing work across index segments.

## How readers find the index

**Private Iceberg study.** The [independent indexer](benchmarks/census/README.md#private-iceberg-compaction)
uses a real Iceberg v2 table. Its single-table catalog points to the latest
metadata JSON on R2. An observer reads committed manifests, compares file
identities and publishes a separate index manifest for that snapshot.
A reader finds the index through the same snapshot and fetches only changed
segments. This was tested with independent processes on one host. In the
[3.60 GB trial](benchmarks/results/census/ICEBERG.md), the writer took
0.52 s to identify changed files and 30.78 s from commit to publication.
One warm reader fetched 11.54 MB and reached its first lookup at 32.43 s.
One hundred similar readers would download around 1.15 GB collectively.
At 500 ms intervals they could also issue 200 catalog checks per second
when idle. Use shared notifications to wake readers and retain periodic
reconciliation to recover missed commits. That suggestion is unmeasured.

**Earlier baseline.** The [CELLxGENE benchmark](benchmarks/census/README.md) supplies a
snapshot and runs the ZeroLang indexer and SQL readers on one host. Each
row group has a sorted list of distinct feature IDs. The
[file record](benchmarks/census/storage.py) ties those lists to a specific
Parquet file digest. The [manifest](benchmarks/census/packs.py) is a directory
of compressed batches. It gives the file range, byte length and content hash
of each batch. The test passes the manifest hash and length directly to the
restore routine. An independent host has no automatic way to discover them.

In the [recorded update](benchmarks/results/census/stream.json), all lists were
usable locally at 9.66 s. R2 confirmed the 364-byte manifest at 10.39 s. Its
eight entries referenced 26.91 MB of compressed data, including two existing
batches. A separate full recovery took 1.48 s. That measures one restore.
We have no fleet-wide visibility measurement.

**Multi-node proposal.** Use R2 itself as the directory of manifests. A query fixes one
[Iceberg snapshot](https://iceberg.apache.org/spec/#scan-planning) before
consulting the secondary index. Both writer and reader can derive the path
from that snapshot and the index definition.

```text
index/v1/{table-uuid}/{field-id}/{snapshot-id}/manifest

S1  files A, B     M1 → existing batch for A + existing batch for B
S2  files A, C     M2 → existing batch for A + new batch for C
```

1. A commit notification wakes the index writer. Periodic reconciliation
   catches dropped events. Read committed file identities from Iceberg,
   reuse unchanged entries, build C and retire B from the new directory.
   New manifest entries need a stable mapping to immutable file versions.
   The positional slots in the benchmark alone cannot provide that mapping.
2. After the batches are durable, create the complete manifest at S2’s path
   using [R2 conditional PUT](https://developers.cloudflare.com/r2/api/s3/api/)
   with `If-None-Match: *`. Bind it to the table, snapshot, field and index
   definition. Authenticate the publisher and verify referenced objects.
   On a retry, check any existing manifest before accepting it. Keep S1 for
   its readers. Publishing the index requires no further Iceberg commit.
3. Each node checks the known path on demand, on notification or by polling.
   A cold read needs one manifest GET before batch retrieval. This saves
   one dependent GET compared with a separate pointer to the same manifest.
   A node holding A needs only C’s new batch in this example. A verified
   cache hit requires zero index GETs. Snapshot resolution and Parquet reads
   are separate costs. Large indexes also need the key routing described above.
4. If a node misses publication, it still reads S2. It may reuse A’s verified
   coverage, must ignore B and must read C until coverage arrives. If C has
   two groups and only one contains 42, that node reads one extra group.
   Both return the same count after SQL and applicable deletes. This
   assumes a reader capable of applying the snapshot’s delete semantics.

The next distributed measurement should time commit, publication, discovery
and verified installation **per node**. A poll interval of T adds 0 to T
discovery delay under successful regular polling, averaging T/2 for uniformly
timed arrivals. Measure download cost separately for warm and cold readers.
Neither discovery nor publication requires all readers to switch together.

## Refresh without a table-wide rebuild

1. Capture a signed or otherwise trusted file identity, indexed schema,
   null semantics and row-group coordinates as part of the write or
   compaction. Ideally the writer already has decoded column values and
   emits one small versioned summary alongside the Parquet file. If it
   cannot, an asynchronous worker reads the indexed column ranges once.
   Record writer overhead or the bytes reread. No work is free.
2. Consume table commits, using a notification as a wake-up. Deduplicate
   by table, file version, field and format. Reconcile with the snapshot
   lineage after missed, repeated or out-of-order events. Apply bounded
   microbatches. Do not wait for compaction to discover inserts.
3. Group membership records by index shard. Persist immutable runs with
   checksums, publish their root and coverage for a snapshot together, then
   fold small runs into larger ones in the background. Track persistent
   bytes written per byte of new membership including replication. Bound
   the number of runs a lookup must contact. Keep an explicit exception set
   for holes in progress, even with a high watermark.
4. In a query pinned to snapshot S, let L be the set of eligible live file
   versions and C the subset with complete usable coverage. Candidate files
   are **(postings for the key intersected with L and C) union (L minus C)**.
   For a coarse index, scan unknown units in full. Apply the complete
   predicate, null rules and applicable deletes on read. Every true hit is
   in a covered unit that reports the key or an uncovered unit retained by
   the union. This argument depends on complete, correctly versioned postings.
   A missing index entry is never by itself proof of no matches.
5. Compaction replaces files and physical offsets even when values do not
   change. Remove superseded files from the new snapshot. Do not substitute
   an old posting for a replacement file. Protect old files and index runs
   until pinned readers and retained snapshots release them. Support delete
   files and deletion vectors through a snapshot-aware reader, or reject
   snapshots requiring unsupported semantics. Falling back to reading raw
   files would be wrong there.

This follows the snapshot, manifest and delete model of the
[Iceberg specification](https://iceberg.apache.org/spec/). None of these
experiments connects to a production catalog. The initial data replay uses
explicit append, replacement and removal operations.

### When can compaction keep the old work?

Iceberg’s Java [snapshot event](https://github.com/apache/iceberg/blob/main/core/src/main/java/org/apache/iceberg/events/CreateSnapshotEvent.java)
identifies the commit. [Snapshot changes](https://iceberg.apache.org/javadoc/1.12.0/org/apache/iceberg/SnapshotChanges.html)
identify added and removed data and delete files. Neither guarantees a
mapping between old and new Parquet row groups. An index writer can keep
the coverage for unchanged files and retire removed files in the new
version. A manifest-only rewrite leaves memberships alone.

* **Same groups in the same order.** The [group oracle](benchmarks/results/movielens/group-oracle.json)
  checks all 84,432 keys over 256 groups in the 128-, 32- and one-file
  layouts. Their 3,039,568-byte membership tables agree. The suffix
  recording group counts occupies 256, 64 and 2 bytes respectively.
  The experiment serializes the entire file. A lake design could store
  the stable membership separately and publish a small versioned map
  to physical ranges. New paths, file identities and offsets still cost
  work. Reuse requires a trusted mapping from old groups to new ones.
  In the [3.65 GB local experiment](benchmarks/results/census/README.md#how-update-time-scales-with-the-change),
  162 input files became 81. A prototype map referenced old lists with
  18,712 bytes. The current reader needs a repacked 20.63 MB update.
* **Whole groups combined.** If all rows from several parents form one
  output with unchanged keys, the complete output membership is the
  union of the input memberships. The [sixteen-file test](benchmarks/results/movielens/README.md#reusing-index-entries-when-files-merge)
  needed a peak buffer of 226 KB and no extra source reads. A cold fetch
  of the summaries would cost 213.5 KB on average, only 18.3% less than
  the 261.3 KB compressed column, potentially spread over sixteen objects.
  Keep the entries near the writer while it combines small files. If
  they are cold, compare the extra request cost with a single column read.
* **Rows sorted, split, changed or removed.** File membership alone
  cannot identify new positions. The union can be a conservative
  superset for a pure split, potentially a very expensive one. For new
  or transformed keys even that can be wrong. Rebuild from the writer
  stream when possible, or declare the new output uncovered. An old
  reader must continue to use its own snapshot throughout.

## Budget the missing coverage

**Measured reason to build at the writer.** In the [32M-row control](benchmarks/results/movielens/capture.json)
the raw decoded INT32 input is 128.0 MB. Its Parquet column occupies
67.52 MB. Sending that raw column to a second service would move about
1.90× as many data bytes as fetching the compressed column again. Instead,
forming membership locally would send 3.53 MB of packed file summaries
or 12.60 MB of group summaries, about 19.1× or 5.36× less payload than
the column respectively. These are sizes before RPC overhead, replication
or further compression. With unique IDs in every row a list may be as
large as the original column. Track bytes per distinct key on a second
dataset before projecting a savings ratio to the lake.

At 100 new files/s, one second of lag leaves about 100 files outstanding
in a steady flow. Scanning their footers per request can cost four extra
waves at 32-way concurrency, even for a key absent from the table. Keep
a small searchable recent index or a complete conservative summary at commit
time. Cache new footers once per node. Bound backlog by **uncovered bytes,
file count and age**. If that budget is exceeded, apply backpressure or
route to a slower exact reader. A caller may explicitly request an older
fully indexed snapshot. Never silently return a stale negative.

There is a second source of unnecessary fallback. A query may already hold
a valid snapshot while the current index moves on to new file versions.
In the local 100 changes/s calibration, 157 of 159 unnecessary candidates
on ordinary keyed reads came from this case. They all occurred after the
first seat of a four-arm comparison. This is an intentionally long pin
relative to an immediate lookup. Retaining the old version for the one
active reader eliminated that source in the [short pin trial](benchmarks/results/movielens/stream/pin100.json).
At scale, retain immutable index roots along with the corresponding table
snapshots. Only reclaim runs when no outstanding reader needs them. Bound
lease duration and switch to a full scan of the pinned data if acceleration
cannot be retained. A fresh index watermark alone does not protect reads
that are already in progress.

### Make the newest entries visible before writing a large batch

The [publication replay](benchmarks/results/movielens/README.md#spending-fewer-writes-can-increase-reads)
illustrates why delaying the reader's view can be expensive. At 100 file
changes per second, advancing the visible index every 100 ms instead of
on acknowledgment could reduce 100 uploads/s to ten. At 100 cold
lookups/s it would also add 949 GETs/s and 19 MB/s in our trace. At
500 changes/s the same read workload would add 1,785 GETs/s and 50 MB/s.
These are modeled request counts based on measured payloads for a tiny
rolling window. They are not provider measurements.

Keep current summaries searchable on a small set of nodes. Persist
larger batches independently and acknowledge durability only after
publishing a verified root. Make a reader consult that recent set
and the durable root for its pinned snapshot. If a node restarts,
reconcile from the last complete checkpoint with the catalog. Until
then, scan the live files in any gap. Account for transferring and
replicating recent summaries. The faster publication policy is useful
only if its serving cost is below what it saves.

Quantify what happens when that recent index falls behind. Replaying
[the same 380 lookups](benchmarks/results/movielens/README.md#what-happens-to-network-traffic-when-the-writer-stalls)
at 100 changes/s, the earlier and the loaded completion schedules
implied 3.64 KB and 444.70 KB of extra cold reads per search. At 100
lookups/s that difference is 44.1 MB/s. The example compares schedules
under different host conditions. Monitor age and uncovered bytes as well
as average write throughput.

For a 1 PB table changing by 1% a day the new data is 10 TB/day. Suppose
compaction writes three additional bytes per incoming byte, and the indexed
column occupies 5% of each file. An external builder must read roughly
2 TB/day, 23 MB/s on average or 231 MB/s during a 10× burst before retries,
metadata, posting writes and merges. The initial backfill would read about
50 TB, at least 13.9 hours at a sustained 1 GB/s. Emitting summaries during
the existing write could avoid this second read. Measure the extra write
time and amplification, including compactions. A rollback/recovery path
still needs a rebuild mechanism.

MovieLens arrival files are tiny. Sustaining 100 **512 MB** arrivals a
second would imply 51.2 GB/s or 4.42 PB/day. Report files, rows, compressed
bytes, indexed bytes, lag, backlog and compaction rate together. Scaling
a tiny-file updates/s figure by itself is misleading.

## What actually crossed the wire

The [50-query HTTP check](benchmarks/results/movielens/README.md#http-payloads-on-the-same-50-held-out-movies)
measured 70.51 MB per rare query in cold DuckDB and 6.93 MB after file
routing. The range adapter staging data for ZeroDuck used 7.16 MB with
the same files and 0.97 MB after group selection. A 1 GB/s link would
spend at least about 70.5, 6.9, 7.2 and 1.0 ms moving those payloads.
Those are transfer floors only. For example, the 0.97 MB group path
issued 8.1 GETs on average and depends on footer information to locate
the column chunks. After [caching headers and footers](benchmarks/results/movielens/wire-metadata.json)
for the 32 immutable files, the same queries took 2.7 GETs and 0.924 MB.
That saves two thirds of the requests despite a reduction of just 44 KB
per query. The initial 64 GETs and 524,416 bytes pay back after about
12 rare lookups by request count. Popular keys saw no reduction from
group selection. An immediate DuckDB repeat could reuse all the data
for the top band and still sent 32 HEAD requests.

At one million **cold, rare** queries with this distribution, file
selection in DuckDB would avoid roughly 63.6 TB of response bodies,
265.7 million GETs and 29.3 million HEADs. Moving from file to group
selection inside the projected adapter would avoid about 6.19 TB and
18.9 million GETs. These are independent comparisons. Multiplying them
by real prices requires the relevant storage tier, region, cache hit rate
and network route. Count index requests, validation, writes, retained
versions, retries and background compaction on the other side of that
ledger. A cache hit with an object revalidation can have zero data bytes
and still incur a remote request.

### Remote check on public R2

The [public R2 comparison](benchmarks/results/movielens/R2.md) tested
all four paths on identical orders data. With a complete index, about
89% of elapsed time went to fetching ranges. Leaving half the groups
uncovered increased downloads by 2.78 MB per query. The native DuckDB
control still issued one HEAD on each immediate repeat with zero data
bytes. The strongest measured opportunity was to overlap four reads
during backfill. Mean time to full coverage fell from 3.30 s to 1.46 s
at the same 16 GETs and 6.89 MB of data. A writer with the decoded keys
already in memory avoided those reads.

### Private MovieLens measurements

The [four-way replay](benchmarks/results/movielens/PRIVATE-R2.md) pins
snapshots, keys and object versions and uses the same range adapter
for both engines. At 500 changes/s, one second of lag added 1.42 MB
per query on the five timed movies, or 1.42 TB per million equivalent
queries. A model across 20 snapshots predicts 2.78 MB extra per rare
movie. Count *live* versions without coverage. In the rolling stream
every changing object disappeared within 272 ms, so one second and a
27-second backlog incurred identical network costs. In a 64-file burst
the writer avoided 64 GETs and 1.60 MB by supplying decoded keys.

In the [recovery test](benchmarks/results/movielens/PRIVATE-R2.md#saving-and-recovering-the-real-index),
batching 16 entries cut the 64 writes plus a manifest to four writes
plus a manifest. At 500 changes/s, segment uploads averaged 224 ms once
dispatched. Four constantly busy upload slots imply about 286 entries/s
before manifest writes. Even holding that latency fixed, 500/s needs an
average of seven slots plus headroom. More concurrent transfers may
increase latency. Keep visible entries in memory and bound unfinished
work. If latest-version coverage is lost, scan all still-uncovered live
files until recovery. Parallel acknowledgements had gaps in this test.

## Single-node test and decision

The [private DuckDB HTTP control](benchmarks/results/movielens/PRIVATE-R2.md#what-if-duckdb-chooses-its-own-reads)
verified that repeats with zero downloaded data still paid one metadata
request per file. Test concurrent publication and reads next. Include cold
and warm metadata, hot and rare keys, misses, multi-key filters, late arrivals
and compactions. Report separate counts for index reads, footer reads,
data ranges, deletes, retries, bytes, latency percentiles and concurrent
queries. Report any prefetch and cache population costs.

[Parquet page indexes](https://parquet.apache.org/docs/file-format/pageindex/)
are optional. A match on one column does not give byte positions in other
columns. Budget dictionary pages, offsets and row alignment, and fall back
to whole chunks if safe boundaries are unavailable. Skipping a decode after
downloading the entire chunk saves no network bytes.

A single node remains useful while the per-query and aggregate budgets fit.
At a sustained 1 GB/s, 20 MB per request caps the node at 50 queries/s
before overhead. Reducing that to 2 MB raises the bandwidth ceiling to
500 queries/s. Those are units for a decision, not measured throughput.
At high concurrency or when most keys fan out broadly, more reader nodes
or different materialization may be necessary. More workers cannot repair
a plan that asks every index shard about every key.
