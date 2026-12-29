# How fast can an independent reader use a compacted Iceberg table?

28 December 2026 · [Raw counters and timings](iceberg.json) · [Reproduction](../../census/README.md#private-iceberg-compaction) · [Next experiment](../../../CENSUS-PLAN.md#iceberg-compaction-on-private-r2)

**About 13–16 seconds after commit for three roughly 1.2 GB rewrites, and 32.43 seconds for one 3.60 GB rewrite.** On the largest job, Iceberg told the indexer which files changed in 0.52 s. Getting the distinct feature IDs for the new row groups accounted for most of the wait.

These are four individual commits with a warm writer and reader. The clock starts when private R2 acknowledges the catalog update and stops at the first successful ZeroLang membership lookup. The data compaction, warm-up, SQL and checks performed after that lookup have separate measurements. These trials do not establish sustained throughput, a latency percentile or a service guarantee.

## What changed

The table `zeroduck.cells` contains 1,781,883,877 positive counts from the [CELLxGENE Census study](README.md). Its first Iceberg v2 snapshot references 107 existing files on private R2. A PyArrow compactor read every input row remotely, changed the group boundaries, checked every output against the input and wrote fewer files. PyIceberg committed each change as a row-preserving `replace` snapshot. Jobs 1–3 cover disjoint slices. Job 4 rewrites their combined output, so adding all four byte counts counts those rows twice.

| Job | Files replaced | Output | New groups | Rewrite and check | Commit | Files known | Index published | First lookup |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 27 → 18 | 1.217 GB | 576 | 118.56 s | 4.86 s | 1.03 s | 13.48 s | 14.43 s |
| 2 | 27 → 18 | 1.238 GB | 576 | 129.61 s | 2.45 s | 1.07 s | 14.48 s | 15.70 s |
| 3 | 27 → 18 | 1.159 GB | 576 | 140.41 s | 2.67 s | 0.71 s | 11.39 s | 12.57 s |
| 4 | 54 → 45 | 3.603 GB | 1,439 | 577.32 s | 3.59 s | 0.52 s | 30.78 s | 32.43 s |

The final three columns are **cumulative seconds after commit**. Each bar in the dashboard uses that same clock. The rewrite and commit columns show separate durations, with setup between them excluded. The large job covered 1,347,714,137 entries. Its transfer rate varied considerably during the rewrite. Dividing output by time to first lookup gives 79–92 MB/s for the smaller jobs and 111 MB/s for the last one. These numbers describe how much changed Parquet the indexer covered per second. The actual indexer downloads are much smaller.

## Where the seconds went

1. **Discover.** Independent processes checked the table pointer every 500 ms. For job 4 the writer saw the change at 0.19 s and finished reading the snapshot changes at 0.52 s. The compactor supplied no file list, keys or relocation map. The writer retained references for 26 unchanged files.
2. **Build.** Each new row group needed a list of the distinct feature IDs it contains. With eligible encoding statistics, the writer fetched the compressed ID dictionary alone for each group after checking file identity and footer metadata. Four resident ZeroLang workers processed these pages. The writer uploaded a compressed segment per replacement file and published the snapshot's manifest last.
3. **Load.** A separate reader discovered the manifest at 30.82 s. It fetched and installed 45 segments, reused the other 26 and completed a lookup at 32.43 s. All 2,271 live group lists matched reference digests. Six probes, including a missing key, and a separate PyIceberg file plan all agreed.

Job 4 spent 30.26 s between identifying the file changes and publishing the index. Its 1,439 dictionary GETs took 292.13 request-seconds in aggregate. At most ten ran together, so **at least 29.21 s** of that window had one or more dictionary requests in progress. This bound includes the client and bridge. It does not isolate Cloudflare processing time. The 3.41 s spent in the worker calls overlapped the transfers. Adding those numbers would double-count time.

**More parallel reads gave mixed results.** Replaying the same four sets of files twice in opposite request-limit order reproduced all 16 manifests exactly. Allowing 20 reads instead of 10 shortened preparation in five of eight pairs. The median paired reduction was 24.2%. For job 4, the two 10-request trials took 17.32 and 17.78 s. Their 20-request partners took 7.44 and 10.93 s. The smaller jobs went both ways. Replays exclude discovering a commit, uploading and loading an index. They ran later under different network conditions. The live benchmark keeps its original limit of ten.

## Network and request cost

All byte units below are decimal. Counts are HTTP operations at the private R2 adapter. GETs include polling and misses. Headers, TLS, transport overhead and internal service traffic are outside the counters.

| Job | Indexer down | Indexer up | GET + HEAD | PUT | Warm reader down | Reader GETs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 35.98 MB | 4.62 MB | 616 + 18 | 19 | 4.69 MB | 65 |
| 2 | 36.92 MB | 4.64 MB | 607 + 18 | 19 | 4.69 MB | 59 |
| 3 | 37.13 MB | 4.66 MB | 607 + 18 | 19 | 4.71 MB | 54 |
| 4 | 92.97 MB | 11.49 MB | 1,498 + 45 | 46 | 11.54 MB | 120 |

For job 4, the indexer downloaded **2.58% of replacement size**, including 89.96 MB of dictionaries, 2.95 MB of footer ranges and about 56 KB of catalog and Iceberg metadata. The compactor separately downloaded 3.618 GB and uploaded 3.603 GB, including commit work. The reader made 60 checks before the index existed. Warming both observers consumed another 20.33 MB. No recorded live job needed a retry.

The [R2 Standard price list](https://developers.cloudflare.com/r2/pricing/) charges $4.50 per million Class A writes and $0.36 per million Class B reads. Direct egress is free. Counting every observed attempt at list rates, **1,000 repeats of job 4** correspond to about **$0.76** for indexing, **$0.04** for one warm reader and **$0.39** for compaction. These are proportional estimates before account-wide allowances and billing-unit rounding. They exclude storage, continuous polling and compute. One idle process polling every 500 ms issues about 5.18 million GETs per 30 days, roughly $1.87 at list rates. One hundred warm readers loading the last update independently would fetch about 1.15 GB in total.

Registering the existing table took 7.11 MB of downloads. A separate initial build over 4.784 GB downloaded 207.73 MB and published 26.97 MB in 36.80 s. An empty reader installed the initial index and probed it in 6.79 s. Keeping all five snapshots added about 7.27 GB beyond the existing corpus, mostly replacement Parquet. At December 2026's $0.015 per GB-month, that is about $0.11 per month before allowances or rounding. No old snapshots or files were removed.

The complete saved trials include registration, initial build, cold load, all four physical compactions, their warm-ups and checks, concurrency replays and the seven successful SQL cases. Together they transferred **17.614 GB down and 7.270 GB up**, with 23,907 GETs, 1,150 HEADs and 337 PUTs. That is about $0.0105 of proportional request usage at the rates above. The four live jobs alone account for 7.498 GB down and 7.243 GB up. These counters exclude development attempts, including an incomplete SQL run before the field-ID fix, and the pre-existing corpus upload. An actual account bill depends on total usage.

## The same search at each snapshot

```sql
SELECT count(*), sum(value_count) FROM t WHERE feature_id = 10001;
```

The feature was picked at the 10th percentile of original group coverage in the earlier study. All seven cases returned the same **60 matches and sum of 149** in both DuckDB 2.0.1 and ZeroDuck. We pinned each real snapshot, cached metadata and made fresh R2 range reads for the two SQL columns. Both engines consumed the same staged projection in each case. The staging clock includes sparse-file preparation and the network, and ends before SQL executes. These numbers describe the shared data path. They cannot rank the two engines' native HTTP performance.

| Snapshot | Coverage | Groups read | Data GETs | Download | Staging |
| --- | --- | ---: | ---: | ---: | ---: |
| Initial | Current | 60 | 59 | 85.21 MB | 2.69 s |
| After job 1 | Current | 60 | 59 | 94.54 MB | 3.23 s |
| After job 2 | Current | 60 | 59 | 107.94 MB | 3.36 s |
| After job 3 | Current | 60 | 58 | 119.48 MB | 4.92 s |
| After job 4 | Previous index | 1,449 | 508 | 3,614.87 MB | 106.06 s |
| After job 4 | Current | 60 | 56 | 139.90 MB | 3.95 s |
| After job 4 | Scan | 2,271 | 660 | 4,737.19 MB | 130.89 s |

Three consequences matter for design.

- **An index can lag without giving a stale answer.** We replayed the old index against the new table snapshot. The reader ignored retired files, reused the 26 unchanged entries and searched every uncovered replacement. The current index removed 96.1% of those bytes. This is a replay after the update, so it excludes contention with the active writer.
- **Waiting can be worthwhile for a selective query.** A request at commit could have spent 32.43 s waiting plus 3.95 s staging, compared with 106.06 s staging immediately. This 36.38 s figure combines separate observations. A production reader would need a timeout and a correct fallback. For a broad feature the wait might buy very little.
- **Fewer files can make a selective search cost more.** The first and last snapshot both needed 60 groups. Larger groups raised the read volume 64.2%, even as GET count fell from 59 to 56. If the alternative is reading 3.61 GB while the index rebuilds, a single search that waits for coverage could save about 3.47 GB, over 37 times the 92.97 MB spent finding the new lists.

### Does this result hold for other feature IDs?

We estimated means from the verified ID lists and the original byte ranges of all five snapshots. A vectorized planner applied the same 8 KiB gap and 8 MiB request limits used by the physical queries. Its predicted files, groups, GETs and bytes agreed with all seven measured cases. Only the one SQL example above was downloaded. These are estimates for different search patterns, with no query log assumed.

| Search pattern | Eligible IDs | Initial with index | Final while waiting | Final with index | Saved vs final scan |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rare | 814 | 3.58 MB | 3.601 GB | 5.47 MB | 99.9% |
| Selective | 1,761 | 56.65 MB | 3.613 GB | 89.24 MB | 98.1% |
| Intermediate | 6,408 | 1.805 GB | 3.954 GB | 2.195 GB | 53.7% |
| Widespread | 12,321 | 4.754 GB | 4.727 GB | 4.723 GB | 0.3% |
| All IDs equally likely | 21,304 | 3.297 GB | 4.359 GB | 3.399 GB | 28.2% |
| IDs weighted by row count | 21,304 | 4.755 GB | 4.729 GB | 4.718 GB | 0.4% |

Each ID stays in its original cohort. Rare IDs occurred in 1–5 groups, selective IDs in 6–100, and widespread IDs in at least 90% of groups. The remaining positive IDs are intermediate. We excluded 997 absent IDs from these estimates. Empty answers have their own conservative path.

**The important distinction is how widely each ID is scattered.** A sparse matrix can still put a popular ID in nearly every row group. A planner that knows which files lack coverage can estimate whether a bounded wait has a realistic chance of repaying the delay. Actual query logs and a concurrent replay would be needed to set that policy.

## What is implemented

The [adapter](../../census/ice_catalog.py) stores actual Iceberg v2 metadata JSON, Avro manifest lists, manifests and Parquet files on private R2. It uses PyIceberg 0.12.0 and a conditional pointer for **one table**. The index has its own immutable segments and snapshot-specific manifest, with no extra Iceberg commit. The index writer and reader are separate processes on the same host and share a private Wrangler connection. SQL and the ZeroLang index tools run inside the network-isolated Linux guest. The experiment does not provision a managed catalog or a continuously running index service.

The [Iceberg snapshot](https://iceberg.apache.org/spec/#snapshots) determines which files the reader may use. Following intervening manifests from snapshot 1 reproduced the correct file sets at snapshots 3, 4 and 5. The per-job post-checks compared every live list against the reference, verified six masks and resolved PyIceberg's scan plan independently. The [local integration tests](../../census/test_iceberg.py) also cover conflicting catalog writes, an unpublished index, rollback, delete-file rejection and mixed file generations.

**Compatibility finding.** The original Parquet files lack numeric field IDs. Iceberg's Parquet writer assigned IDs 1, 2 and 3 to the new files. ZeroDuck accepted either generation alone and declined the mixed input. A three-row reproduction showed the same behavior in either order. The [adapter](../../census/ice_sql.py) now verifies the exact legacy schema and Iceberg name mapping and assigns the corresponding IDs in the temporary projections. It rejects conflicting or partial IDs. Stored objects, data pages, offsets and the SQL executable stayed unchanged. The full validation run started again from the initial snapshot after this fix.

**Scope.** This is one unpartitioned, fixed-schema, trusted table with immutable files, eligible dictionary encoding and no row-level deletes. Each reader uses at most 128 files with 32 groups per file in this fixture. The released SQL CLI takes Parquet paths. General Iceberg SQL, delete handling, schema evolution, a multi-host deployment and a petabyte-scale test remain open.

**Option B follow-up.** A [subsequent replay](CAPACITY.md#compactor-handoff) staged verified lists from the compactor’s closed output, then checked the winning snapshot. It eliminated 1,439 dictionary reads and 89.96 MB on job 4. A local rewrite pair added 4.71 s before the commit and the first lookup took 0.96 s after the simulated event, including a real directory upload. Production integration and cleanup of abandoned writes are [future work](../../../CENSUS-PLAN.md#iceberg-compaction-on-private-r2). Relocating pointers alone requires proof that whole groups survived unchanged. This compaction changed the boundaries.
