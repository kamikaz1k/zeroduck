# MovieLens reads on private Cloudflare R2

[Protocol](../../../INDEX-PLAN.md#remote-reads-with-a-delayed-index) · [Reproduce](../../movielens/README.md#private-movielens-replay) · [Public orders control](R2.md) · [Local MovieLens results](README.md)

**A current index saved 30% of the bytes for both engines on the five timed movies.** At 500 changes/s, delaying it by one second added 10.2 requests and 1.42 MB per search. Where a movie's ratings sit in the files matters much more than which SQL engine reads the selected ranges. There is no clear 2× engine advantage on this network path.

**The biggest update win was to let readers use entries while a batch uploads.** At the end of a 64-file burst at 500/s, this saved 69% of the data and cut average search time from 1.72 s to 456 ms in DuckDB and from 1.24 s to 398 ms in ZeroDuck. Batching 16 entries also cut the writes from 65 to 5 including the manifest. [Jump to the recovered-index experiment](#querying-a-recovered-index).

Across the study, **604 private SQL answers passed**. The four-way tests contributed 476 answers on 35,946 timed data GETs, 8,340,106,094 response bytes and zero retries. The separate DuckDB HTTP control added 128 answers. All results are for this experimental path. The release reader is unchanged.

## What ran

The source is [MovieLens 32M](https://grouplens.org/datasets/movielens/32m/), credited to GroupLens and [Harper & Konstan](https://doi.org/10.1145/2827872). The private bucket uses R2 Standard in Eastern North America. Public access is disabled. The timed reads use four persistent connections to an authenticated loopback Wrangler bridge with a [remote R2 binding](https://developers.cloudflare.com/workers/local-development/). A separate Wrangler download verifies one object from each run. An ETag condition and Range request pin each projected chunk. We verify its response length and byte positions before SQL and the SHA-256 after timing. The bridge serves no public endpoint.

For each snapshot the four paths are DuckDB, DuckDB with the external index, ZeroDuck and ZeroDuck with that same index. SQL asks for `count(*)` and `sum(rating_x2)` for a single movie. We keep ratings in half-star units. Each engine fetches its own compressed movie and rating ranges. There is no shared data cache. Timing includes the real ZeroLang lookup when indexed, the bridge, R2 requests, local staging, IPC, SQL parsing, planning, execution and the result. The same Linux ARM64 guest runs a resident DuckDB 2.0.1 CLI and a new ZeroDuck process per query, with four CPUs available. The host stages sparse projected files for both. These are **shared adapter** measurements. Neither engine uses a native S3 client here.

We replay committed file versions and real index acknowledgement times recorded in earlier local runs. Body bytes and wall times come from actual private R2 reads. The 100 and 500 rates describe the simulated arrival clock. We never issued 500 live uploads per second. File admission, warming connections, immutable metadata, index preparation and selecting a snapshot are outside the query timer. Eligible files are the union of known hits and every live file lacking coverage for its exact version. An empty candidate list falls back to a full scan. Each SQL answer must match the independent rating totals for that snapshot. There is no stale-answer allowance.

A snapshot contains 28 fixed files plus eight rolling compaction outputs and up to 16 new small files. This is a subset of the 32M release. For each rate we used five preselected timestamps, one movie from each popularity band, and one timed query per engine and coverage. The two engines alternate leading positions. The two full scans for each key are reused as references across its six indexed conditions. A complete rate therefore yields 70 timed answers. The **first** and **busy** schedules replay exact completion times on the same arrivals under two host loads. The fixed delays instead hide a suffix of newly arrived versions.

## Remote reads

Arithmetic means per search. One MB is one million bytes. The reported request count includes retries. Dollar amounts are normalized per million equivalent searches at the [R2 Standard Class B rate](https://developers.cloudflare.com/r2/pricing/) of $0.36 per million GETs. They exclude free allowances, rounding, index writes, metadata, storage and other services. R2 direct egress is free. Transferring more bytes still consumes bandwidth and time.

| Changes/s | Index coverage | GETs | MB | DuckDB ms | ZeroDuck ms | USD / 1M |
|---:|---|---:|---:|---:|---:|---:|
| 100 | No index | 234.2 | 75.926 | 7,622 | 8,524 | 84.31 |
| 100 | Current | 163.4 | 53.163 | 5,616 | 5,358 | 58.82 |
| 100 | 10 ms | 164.0 | 53.239 | 4,691 | 5,255 | 59.04 |
| 100 | 100 ms | 165.0 | 53.329 | 5,612 | 5,678 | 59.40 |
| 100 | 1 second | 167.4 | 54.101 | 4,856 | 5,761 | 60.26 |
| 100 | First schedule | 163.6 | 53.168 | 4,944 | 5,099 | 58.90 |
| 100 | Busy schedule | 163.8 | 53.291 | 4,683 | 5,026 | 58.97 |
| 500 | No index | 239.0 | 76.070 | 7,843 | 8,107 | 86.04 |
| 500 | Current | 163.2 | 53.218 | 5,621 | 5,901 | 58.75 |
| 500 | 10 ms | 166.4 | 53.370 | 5,153 | 5,422 | 59.90 |
| 500 | 100 ms | 171.0 | 53.860 | 6,428 | 5,916 | 61.56 |
| 500 | 1 second | 173.4 | 54.635 | 5,887 | 5,619 | 62.42 |
| 500 | First schedule | 163.8 | 53.294 | 5,976 | 6,151 | 58.97 |
| 500 | Busy schedule | 173.4 | 54.635 | 6,047 | 5,958 | 62.42 |

The [100/s](remote/private-100.json) and [500/s](remote/private-500.json) runs returned **140 correct answers** and made 24,716 timed data GETs for 7,952,966,026 bytes with zero retries. Admission fetched 296 additional metadata ranges totaling 323,622 bytes. The object checks and uploads are separate. All per-query range counts and byte totals matched the offline replay.

* **Lag is a bandwidth cost even when timings bounce around.** At 100/s a one-second delay added 4.0 GETs and 0.938 MB per search. At 500/s the extra traffic scales to 1.42 TB and $3.67 in marginal Class B requests per million searches of this mix. A delayed index can appear faster by chance. Replays with identical selected ranges on the same key and engine differed from current coverage by a median absolute 643 ms at 100/s (24 comparisons) and 824 ms at 500/s (12 comparisons). Comparisons reuse observations. This sample cannot establish latency percentiles or a precise millisecond penalty.
* **Who benefits?** At 500/s the rare movie needed 232 GETs and 75.86 MB without an index. With current coverage it needed 32 GETs and 10.47 MB. DuckDB took 6.07 s and then 0.91 s, ZeroDuck 7.70 s and then 0.97 s. With one second of lag that grew to 40 GETs, 13.06 MB, 1.54 s and 1.38 s respectively. The most popular movie needed every file even with complete coverage.
* **What limits the comparison?** Waiting for ranges accounted for 81.8% and 86.5% of total current-index wall time across both engines at 100/s and 500/s. This includes the bridge. There is no evidence of a repeatable small engine lead. These timings describe this host, region and adapter.
* **Why did a much longer backlog look harmless?** At 500/s the busy schedule fell 27.03 s behind on average, yet selected exactly the same files as the one-second delay on all five keys. The rolling workload retires every changing file within 272 ms. Both delays leave the same 15 live files uncovered on average. The large stable base dilutes the effect.

## How much does the query mix matter?

The [population calculation](remote-controls/movie-population.json) uses actual compressed lengths and movie membership for 20 pinned snapshots per rate. Each snapshot contains 82,921 to 83,365 movies with ratings. The model weights each snapshot equally, excludes movies absent from the snapshot and verifies the timed cases against the same byte and request counts. The values below are calculated MB per search, with no additional SQL or network timings. A full scan is about 76.07 MB.

| How a query picks a movie | 100/s current | 100/s 1 s late | 500/s current | 500/s 1 s late | Extra at 500/s |
|---|---:|---:|---:|---:|---:|
| Only rare movies (1–5 ratings in the release) | 5.211 | 7.298 | 5.214 | 7.998 | 53.4% |
| Each present movie equally likely | 24.958 | 26.781 | 24.966 | 27.391 | 9.7% |
| Each popularity band equally likely | 51.285 | 52.396 | 51.285 | 52.752 | 2.9% |
| Proportional to ratings in this snapshot | 75.162 | 75.288 | 75.164 | 75.318 | 0.2% |

At 500/s, current coverage saves **67.2%** for a uniform movie draw and only **1.2%** for a rating-weighted draw. Popular films occur in most files. Use a real query distribution to estimate savings before paying to maintain another index.

## Can updates keep up with arrivals?

The [update trial](remote-controls/movie-burst.json) paced 64 existing files at 10 or 2 ms intervals, then repeated in reverse method order. Each method installed the same verified vectors in arrival order. We measured from scheduled visibility through the in-memory index acknowledgement. The writer already has decoded keys. Backfill fetched the compressed movie column, verified its bytes, staged a Parquet projection and ran the extractor for each file. Both include host and guest communication. Upload, metadata admission, durable publication and query contention are excluded.

| Changes/s | Source | Median lag ms | p95 lag ms | Pending at burst end | Extra drain ms |
|---:|---|---:|---:|---:|---:|
| 100 | Writer | 4.7 | 16.9 | 0 | 0 |
| 100 | R2, one at a time | 2,021 | 3,824 | 58 | 3,992 |
| 100 | R2, four in flight | 379 | 788 | 34.5 | 795 |
| 500 | Writer | 2.5 | 10.5 | 0.5 | 0.05 |
| 500 | R2, one at a time | 2,215 | 3,969 | 63 | 4,146 |
| 500 | R2, four in flight | 1,375 | 1,843 | 64 | 1,712 |

Each lag percentile pools 128 observations. Pending files and time to drain are two-run averages at the end of the 640 or 128 ms arrival window. All 768 updates passed. Two short trials cannot tell us why the faster writer burst had a lower p95. Four simultaneous reads brought average completion time at 500/s down from 4.27 s to 1.84 s for the same 64 GETs and 1.596 MB. Writer capture avoided all those rereads. The burst gives no sustained throughput guarantee.

## What compaction changes

The [partition comparison](remote-controls/movie-partition.json) keeps **all 500,004 ratings** visible in two physical layouts. We checked the movie and rating columns against the original CSV in order, then checked that membership in each merged file equals the union of its 16 inputs. A fixed hash selected two movies in each of four categories. They appeared in one earlier file, only the last file, 8–16 files or at least 48 files. Each cell averages eight searches, with the same keys in every row. We shuffled the layouts and coverage and alternated which engine read first. All 176 answers passed. Both engines made 4,474 timed requests combined and downloaded 190,433,850 bytes with no retries.

| Layout | Files still unindexed | GETs | MB | DuckDB ms | ZeroDuck ms |
|---|---|---:|---:|---:|---:|
| 64 appends | No index | 64 | 1.8541 | 1,269 | 1,123 |
| 64 appends | 0 | 18.5 | 0.5374 | 357 | 366 |
| 64 appends | 1 | 19 | 0.5525 | 404 | 375 |
| 64 appends | 5 | 21.75 | 0.6351 | 452 | 416 |
| 64 appends | 10 | 25.5 | 0.7415 | 550 | 545 |
| 64 appends | 50 | 54 | 1.5757 | 921 | 945 |
| 64 appends | 64 | 64 | 1.8541 | 1,271 | 1,258 |
| 4 merged files | No index | 4 | 1.2894 | 228 | 208 |
| 4 merged files | 0 | 2.375 | 0.7659 | 144 | 146 |
| 4 merged files | 1 | 2.5 | 0.8070 | 152 | 170 |
| 4 merged files | 4 | 4 | 1.2894 | 184 | 175 |

At 500 appends/s, **100 ms of lag** leaves 50 new files without coverage. On separate files that raised requests from 18.5 to 54 and almost tripled bytes. Both readers took about 2.6× as long. At 100/s, 100 ms leaves ten uncovered. A merged file is considered uncovered if any input awaits indexing. One second exceeds the entire 64-file arrival window at both rates. Equivalent delayed states reuse the same measurements. Once everything is unknown, indexed and unindexed paths select identical data.

**Merging helped because it eliminated round trips.** With full coverage, requests fell 87% and mean time fell 60% for each engine, even though the larger files increased bytes by 43%. There is a clear downside for individual lookups. The two movies that appeared in only one earlier file still needed one GET each and the average payload jumped from 31.8 KB to 320.8 KB. Both layouts use whole row groups. Compaction combines 16 small groups into a single larger one, so the reader cannot skip the other rows anymore.

### Extra query traffic during catch-up

The [model](../../movielens/remote_burst.py) combines the eight observed file selections with the completion time of every index entry in the two update bursts. Each entry saves a request only for movies absent from its file. Multiply that miss probability by the file’s projected size and the seconds it remained unindexed after arrivals stopped. Sum across files and multiply by the assumed query rate. The first two columns below count extra GETs per search. The last column estimates total extra downloads across all searches after the burst until the index catches up.

| Changes/s | Index source | GETs at end | GETs after 1 s | MB total at 10 searches/s |
|---:|---|---:|---:|---:|
| 100 | Writer | 0 | 0 | 0 |
| 100 | R2, one in flight | 41.06 | 31.13 | 23.74 |
| 100 | R2, four in flight | 24.69 | 0 | 2.81 |
| 500 | Writer | 0.25 | 0 | <0.001 |
| 500 | R2, one in flight | 44.75 | 35.25 | 28.48 |
| 500 | R2, four in flight | 45.50 | 28.19 | 14.64 |

These estimates assume uniform choice among the eight test movies, arrivals independent of completion and no contention from the queries. They exclude the 1.596 MB each backfill downloads. The figure for writer capture excludes remote index publication. That extra step is measured below.

### What if DuckDB chooses its own reads?

In a [separate HTTP control](remote-controls/movie-httpfs.json), the host DuckDB 2.0.1 library with four threads requested its own byte ranges using `httpfs`. A read-only loopback endpoint forwarded every HEAD and GET to the same private objects and checked each response against the pinned source. DuckDB starts with empty caches for each pair. It repeats the identical query on the same connection. The input files match the four-way comparison for all 128 answers. Each row averages eight samples per phase.

| Files | Coverage | First MB | First ms | Repeat ms | HEADs per phase |
|---|---|---:|---:|---:|---:|
| 64 | No index | 4.572 | 816 | 299 | 64 |
| 64 | Current | 1.323 | 321 | 200 | 18.5 |
| 64 | 10 pending | 1.826 | 477 | 207 | 25.5 |
| 64 | 50 pending | 3.862 | 709 | 311 | 54 |
| 4 | No index | 4.140 | 389 | 138 | 4 |
| 4 | Current | 2.462 | 287 | 108 | 2.375 |
| 4 | 1 pending | 2.593 | 305 | 116 | 2.5 |
| 4 | 4 pending | 4.140 | 422 | 135 | 4 |

All 64 first reads fetched the entire contents of the selected files in one GET per file. Each immediate repeat downloaded zero body bytes but still issued one HEAD per file. Totals were 1,399 GETs, 2,798 HEADs, 199,344,075 bytes and zero retries. These are tiny files. Large Parquet objects can behave differently. A cold first read of all 64 files was faster here than in the guest despite transferring more bytes. The host process, driver, cache, request scheduling, staging and guest communication differ. Use these numbers to understand DuckDB’s I/O behavior. Only the four-way results use matched conditions.

## Saving and recovering the real index

The [persistence trial](remote-controls/movie-publish.json) uses the same 64 arrivals. The ZeroLang writer sends each verified vector out of the guest. We upload those actual bytes as one immutable segment per file or per 16 files with four PUTs in flight. The last PUT stores a manifest that identifies the exact set of segments in order. Its hash is the immutable root. Each trial uses an independent generation. Objects cannot be overwritten by the benchmark.

Local lag includes generating, installing and receiving a vector. Segment lag includes the wait to fill a batch, queueing and R2 acknowledgement. Both are measured from scheduled file visibility. Root delay is the additional time **after the burst ends** before the complete manifest is acknowledged. Cold fetch starts with a known root hash and includes one HEAD and GET per index object through a fresh Wrangler session. It excludes process startup and loading the verified vectors into memory.

| Changes/s | Files per segment | PUTs incl. root | Local p95 ms | Segment p95 ms | Root delay ms | Cold fetch ms |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 1 | 65 | 18.6 | 2,830 | 3,065 | 3,218 |
| 100 | 16 | 5 | 14.1 | 412 | 449 | 354 |
| 500 | 1 | 65 | 178.7 | 2,914 | 3,233 | 2,793 |
| 500 | 16 | 5 | 13.5 | 283 | 382 | 610 |

We ran the four combinations twice in reverse order. Percentiles pool 128 entries per cell. Root delay and fetch time are two-run means. Batches share an acknowledgement, so there are only eight batch completions behind a 16-file p95. The 500/s batched cold fetch varied from 396 to 823 ms. At 500/s, smaller batches coincided with a slower local writer as well. Two runs cannot isolate the cause. Grouping 16 files cut segment PUTs by 16×, all PUTs by 13× and total bytes by just 0.54% (842,708 to 838,148 bytes). At the [Standard Class A rate](https://developers.cloudflare.com/r2/pricing/) that saves $270 per million equivalent 64-file bursts before allowances and rounding.

**Recovery.** A fresh Wrangler session retrieved every root and all referenced objects. The host matched all 512 recovered vectors to their original source versions and independent hashes. A fresh guest process per root ran eight probes with full coverage and again with the first segment withheld. All 128 selections were exact or conservatively included the missing files. There is no catalog or mutable “latest” pointer. This checks recovery given a known manifest, leaving atomic discovery and retention across concurrent table commits for later work.

## Querying a recovered index

The [final replay](remote-controls/movie-boundary.json) fetched an immutable root and all four index segments from R2, totaling 838,148 bytes and five HEADs plus five GETs. That took 243 ms before verification, separately from query time. We replayed coverage at the end of each 640 or 128 ms burst over these restored vectors. **Local** means the writer had already installed the vector. **R2** means its segment had received an individual PUT acknowledgement. Using this second policy before the manifest is ready would require a separate feed of available segment IDs. A reader with only a completed manifest must wait for it or scan uncovered files.

Each engine reran the same eight SQL searches for each distinct coverage and a full scan. We used the 64 append files, a fresh data download per query and an in-memory index. We timed each unique state once, then averaged across the two corresponding publication schedules. Duplicate states share the exact same observation, including at different rates. The 160 SQL answers matched the CSV totals. The 6,756 data GETs returned 196,706,218 bytes without retries.

| Changes/s | Coverage | Files per write | Files missing | GETs | MB | DuckDB ms | ZeroDuck ms |
|---:|---|---:|---:|---:|---:|---:|---:|
| Both | No index | — | 64 | 64 | 1.854 | 1,312 | 1,477 |
| Both | Current | — | 0 | 18.5 | 0.537 | 356 | 428 |
| 100 | Local | 1 or 16 | 0 | 18.5 | 0.537 | 356 | 428 |
| 100 | R2 | 1 | 55.5 | 57.625 | 1.677 | 1,167 | 1,067 |
| 100 | R2 | 16 | 32 | 41.375 | 1.216 | 873 | 848 |
| 500 | Local | 1 | 30 | 39.875 | 1.167 | 815 | 875 |
| 500 | Local | 16 | 2 | 19.688 | 0.573 | 456 | 398 |
| 500 | R2 | 1 or 16 | 64 | 64 | 1.854 | 1,723 | 1,239 |

At 500/s with batches of 16, immediate visibility avoided roughly **44 GETs and 1.28 MB** per query at the burst boundary. At 100/s it avoided 23 GETs and 0.68 MB. The elapsed times are noisier. At 500/s both the R2-only policy and full scans requested every file. Their times still differed substantially.

**An out-of-order completion mattered.** One 100/s run had acknowledgements for the first eight files and the tenth. The ninth was pending. Treating the maximum acknowledged ID as a continuous prefix could silently omit a real match. Record coverage per immutable version, or advance a contiguous watermark only when earlier gaps close. Include every uncovered file when reading.

## Could four uploads keep up?

At 500 changes/s the eight batched segment PUTs took a mean **224 ms** from dispatch to acknowledgement. With four slots always busy, 16 entries per PUT and no change in service time, the estimated ceiling is `4 × 16 / 0.224 ≈ 286 entries/s`. The same calculation gives about 21 entries/s for individual uploads. The 100/s batched sample implies 264 entries/s. These are capacity estimates from short bursts. They exclude manifest writes and any increase in latency under sustained traffic.

At 500/s, keeping the same batch size and service time would need seven simultaneous uploads on average before any headroom. Doubling the limit to eight would give an optimistic 572 entries/s. If the link is already full, additional concurrency may do little. Test sustained queue growth and bytes per second before adopting a larger limit. The break-even mean PUT time for four slots at 500/s is 128 ms.

## Decision and limits

Start with writer capture, immediate local visibility and batched persistence. For these bursts that avoided all 64 key-column rereads and cut index PUTs by 92% compared with uploading each entry separately. Sixteen is a tested example. A production batch should also have time and byte limits, especially in low traffic. The snapshot reads and PUT acknowledgements here are real. Arrivals and coverage are replayed, and the SQL timings do not include concurrent writer contention. Two short bursts cannot establish sustainable 500/s ingestion. The next useful check is a longer run with overlapping reads and writes, bounded backlog, an interrupted writer, and recovery from the authoritative table snapshot.

The private test retained 164 Parquet objects (270,383,783 bytes) and 280 index objects (6,723,424 bytes). The study verified all data objects by individual metadata requests and reloaded all index objects. Counters exclude HTTP headers, TLS, the bridge's internal traffic and provider billing adjustments. No MovieLens records, remote credentials or manifest addresses are included in the published measurements.
