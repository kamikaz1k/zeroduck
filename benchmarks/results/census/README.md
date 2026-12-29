# Can a secondary index keep up with gigabyte-scale jobs?

[Live publication and the five index experiments](PROTOCOL.md) cover
independent readers, correctness checks, time from commit to visibility,
actual SQL during changes, parallel builds and widely scattered matches.
The [study guide](../../census/STUDY.md) includes reproduction steps.
[The largest index](PROTOCOL.md#what-fits-at-781-million-files) used
7.81 million synthetic file descriptions on disk. The [network comparison](PROTOCOL.md#do-independent-headers-save-traffic)
used 1.95 million descriptions on R2. The [offline summary](protocol-checks.json)
links the calculations to 67 input digests.

[Partitioning the index directory](PARTITIONS.md) checks localized and
scattered reads on the same five Iceberg snapshots. It measures request
count, unchanged coverage, update lag, and limits for a synthetic inventory
much larger than the original table.

[Capacity and read performance](CAPACITY.md) measures the cost of the
new limits, selective index downloads and a writer building during
compaction. It separates pre-commit work from the time to a usable lookup.

**Follow-up.** [Physical Iceberg compactions on R2](ICEBERG.md) reached a
separate reader in 12.57–15.70 s for three ~1.2 GB changes and 32.43 s
for 3.60 GB. The timer starts at snapshot commit. The earlier tests below
supplied a file set to the indexer.

[Plan](../../../CENSUS-PLAN.md) · [Reproduce and verify](../../census/README.md) · [Previous MovieLens study](../movielens/PRIVATE-R2.md)

**All 12 jobs met a twenty-second deadline. Only 8 of 12 met ten seconds.** Every 3.65 GB job reread and verified all the local Parquet data and published 20.63 MB of new index objects to private R2. Four persistent ZeroLang workers shared the guest CPUs with SQL. These are repeated logical replacements of the same files. The initial source upload, actual data commits, production writer integration and Iceberg catalog are outside the clock.

An isolated job took 10.39 seconds from a local Parquet directory. Starting after the data had moved to R2 took 52.31 seconds using eligible dictionaries or 149.62 seconds using full key columns. A separate 2.28-second result assumes the writer already has its dictionaries available. Both SQL engines still read the original rows.

[Repeated 3.65 GB jobs](#repeated-365-gb-jobs) · [Rolling 1.2 GB jobs](#rolling-12-gb-jobs) · [Cold R2 queries](#when-the-index-is-late) · [All 21,304 present features](#how-typical-is-the-selective-result)

## Dataset

We used the [mouse primary motor cortex dataset](https://cellxgene.cziscience.com/collections/ae1420fe-6630-46ed-8b3d-cc6056a66467) from [Yao et al., Nature 2021](https://doi.org/10.1038/s41586-021-03500-8), as distributed through [CZ CELLxGENE Census](https://chanzuckerberg.github.io/cellxgene-census/) on 2025-11-08. The [layout](layout.json) pins the 8.49 GB H5AD by checksum. The experiment uses only integer coordinates and positive counts from the public sparse matrix. It preserves source order and whole cells.

| Quantity | Whole table | Largest one-shot append |
|---|---:|---:|
| Parquet | 4,784,053,726 B | 3,646,459,829 B |
| Entries | 1,781,883,877 | 1,347,714,137 |
| Files | 107 | 81 |
| Groups | 3,416 | 2,584 |
| ZeroLang membership lists before transport | 200,608,160 B | 153,371,672 B |

The matrix has 406,187 cells and 22,301 features. It is 19.67% populated and has 55.7 times as many entries as MovieLens 32M. This is an expression-count workload. A much sparser variant table, different ordering or a different query distribution could have very different coverage. Sizes use decimal MB and GB unless specified.

## What it costs to update

Four workers share four Linux ARM64 guest CPUs. Host file transport, integrity checks, compression of the finished index and R2 I/O are additional. Times start when a job becomes available, after setup. Each published generation includes two preexisting batches from the unchanged files, six new batches and a new root. Only the six changed batches and root are written. Private R2 replies, verified returned bytes and every guest membership list are checked. File-based builds prefetch one file. Fetch and build times overlap.

| How the new keys arrive | Data downloaded | Data GETs | First file verified | All local | Published | Reload and check |
|---|---:|---:|---:|---:|---:|---:|
| [Decoded keys on guest disk](capture.json) | 0 | 0 | 0.53 s | 25.31 s | 26.22 s | 1.49 s |
| [Whole key column](backfill.json) | 2,518.66 MB | 2,584 | 9.53 s | 148.94 s | 149.62 s | 2.41 s |
| [Dictionary pages](dictionary.json) | 153.42 MB | 2,584 | 4.78 s | 51.89 s | 52.31 s | 1.54 s |
| [Local Parquet, one reader per group](closed.json) | 0 | 0 | 0.46 s | 19.81 s | 20.44 s | 1.34 s |
| [Local Parquet, four resident workers](stream.json) | 0 | 0 | 0.12 s | 9.66 s | 10.39 s | 1.48 s |
| [Pre-supplied writer dictionaries](encoder.json) | 0 | 0 | 0.03 s | 1.51 s | 2.28 s | 1.22 s |

Downloads and data GETs cover R2 data bodies only. The two remote paths also perform 81 HEADs and 162 metadata GETs totaling 899 KB. Their elapsed times include that work. An extra HEAD before each publication confirmed the new root did not yet exist. All six versions passed full remote recovery. Each contains the same original 200,608,160 bytes after decompression. The time from local completion to manifest acknowledgment was 0.43–0.90 seconds.

**The producer advantage depends on having the keys.** The clock excludes fixture construction, transport startup, the original data upload, and preparing the worker. Staging the full 7.13 GB decoded-key fixture, hashing it and setting up the guest cost 104.00 seconds in the first path. The remote paths had 2.34 and 0.69 seconds of guest setup. Adding those measured costs gives 130.21, 151.96 and 53.01 seconds respectively. Real capture should consume decoded values as the producer writes. We did not time modifying a production producer or rereading an H5AD at commit time.

[Data admission](admission.json) was separate. We had already uploaded the first 57.6 MB object while checking the private route. The remaining 106 uploads transferred 4.73 GB in 209.55 seconds. The final corpus was verified with immutable identities and an independent Wrangler download. No data file was uploaded again for simulated versions.

### What the writer can supply

**If only closed files are available**, both local Parquet paths read and hash all 3.65 GB, validate each footer and forward the same 153.42 MB of eligible dictionary pages, including their headers in that count. The first starts an existing key reader per group. The [second](../../census/closed.py) forwards the original compressed bodies to four [persistent ZeroLang processes](../../../engine/index/snappy-source.sh). That avoids 2,584 process launches and repeat parsing of temporary column metadata. The guest's summed time across files fell from 17.24 to 3.00 seconds. Hashing plus file reads took 5.81 seconds on the latter path and overlapped the guest. No assumption of cold local disk cache.

The streaming run had a separate 39.78 s setup delay while an earlier large duplex test stalled the guest command pipe. We changed that validation to compare files inside the guest. Setup finished before the timed change began. The per-group path took 0.75 s to set up. The [image checks](../../census/snappy_check.py) verified 153 reused words including all 44 branch targets, then 70 valid dictionary frames and nine rejection cases. This does not establish a formal proof of the new binary.

**Repeating the worker comparison with the network in the loop** reduced the gain. In [matched pairs](stream-pairs.json) using eight files twice in reverse order, we alternated the two methods and timed through installation and verification. All 64 builds produced exact source memberships. Each R2 method fetched 30.34 MB in 512 data GETs with zero retries. These pairs are serial file measurements without publication. A bulk pipeline can overlap retrieval and processing.

| Source | Persistent worker wins | Median of speedups | Ratio of total times | Median time per file, before → after |
|---|---:|---:|---:|---:|
| Local Parquet | 16/16 | 3.24× | 3.77× | 244 → 67 ms |
| Private R2 dictionaries | 12/16 | 1.24× | 1.18× | 972 → 783 ms |

**If the producer exports every distinct key**, it can hand over 38,337,750 unsorted entries (153.37 MB framed) in place of 1,347,714,137 row values (5.39 GB framed). We reconstructed that input from the [original writer's dictionaries](producer.json) with PyArrow outside the clock. Whole-table preparation including integrity checks cost 4.52 s, and guest staging 2.23 s. In [16 interleaved pairs](producer-paired.json) the smaller input won every time with a median 6.23× gain through verification, 2.65–9.35× across pairs. Those comparisons exclude publication. The persistent ZeroLang builder did the indexing for both. A producer that falls back to plain encoding must supply the missing keys or retain the original column for a rebuild.

### Why the dictionary path is safe here

A Parquet dictionary lists possible values within one column chunk. If every data page uses dictionary codes, every non-null value that can match must be in that dictionary. The dictionary may also contain unused entries. A hit only authorizes a read. The original SQL checks every row it receives. Missing coverage always stays eligible.

The [transport](../../census/dictionary.py) checks the physical type, field, codec, offsets and [per-page encoding statistics](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift). A PLAIN fallback data page can contain a new value, so seeing a dictionary offset alone is insufficient. Missing or mixed statistics send that file through the full key path. Bad pages or inconsistent versions stop the experiment. The compressed [PLAIN dictionary payload](https://parquet.apache.org/docs/file-format/data-pages/encodings/) is forwarded untouched with temporary column metadata. The existing ZeroLang Snappy reader extracts the integer keys. No query runs on the temporary dictionary projection.

All 2,584 groups qualified here. We compared each membership list byte-for-byte with an independent list from the source. Tests cover checksums, unsupported types, mixed pages, absent statistics, NULLs and an unused dictionary key. This relies on pinned, trusted writer metadata. It is neither a proof of the entire reader nor support for arbitrary untrusted Parquet.

**Paired follow-up.** The full runs took place minutes apart. In a [separate matched test](paired.json) we took eight evenly spaced files, alternated method order, then reversed both file and method order. Dictionary reads won 16 of 16 pairs through verified installation, with a 2.23× median speedup and 1.94–2.75× range. Both paths made 512 data GETs. The body totals were 30.34 MB and 499.33 MB. Excluding publication here isolates retrieval and local installation. The request count helps explain why 16.4× fewer bytes yielded a much smaller wall-time improvement.

### How update time scales with the change

We [timed 108 local preparations](scale-local.json) on one host, rotating through all six orders of the three methods at each size. Each row shows the median of six runs per method. The volume is the size of the replacement Parquet files counted once. MB/s is this volume divided by elapsed time, even for methods that skip reading the data.

| Changed | Groups | Read local Parquet | IDs from writer | Repack cached lists | Compressed update |
|---:|---:|---:|---:|---:|---:|
| 41 MB | 24 | 67 ms | 17 ms | 3 ms | 0.20 MB |
| 264 MB | 184 | 294 ms | 150 ms | 34 ms | 1.49 MB |
| 522 MB | 376 | 467 ms | 243 ms | 62 ms | 3.03 MB |
| 1.04 GB | 760 | 1.37 s | 437 ms | 103 ms | 6.12 MB |
| 2.03 GB | 1,464 | 3.26 s | 1.88 s | 280 ms | 11.73 MB |
| 3.65 GB | 2,584 | 6.89 s | 2.57 s | 924 ms | 20.63 MB |

At 3.65 GB the rates were **529, 1,421 and 3,946 MB/s** respectively. The first method reads and hashes each file and uses its compressed key dictionaries. The second starts with the writer’s unsorted dictionary entries staged in the guest. Both build and install lists in ZeroLang. The third uses verified lists in host memory and skips a fresh guest installation. All three check group membership, compress the output batches and hash the new manifest. Their manifest hashes matched at each size. Each batch decompressed to the independent reference.

This measures preparation only. It excludes data rewriting, staging producer inputs, preparing the old cache, network publication and reader refresh. The 3.65 GB local-file runs ranged from 3.96 to 9.52 s. Use the [repeated R2 measurements](#repeated-365-gb-jobs) to judge deadline risk. Separate single-job publication trials include transport and can overlap work, so their clocks cannot be added to these medians.

**What if we only change pointers?** The [fixture](../../census/compaction.py) reconstructed 162 smaller inputs from 81 outputs and verified that their compressed group bodies matched byte for byte. This setup took 120.79 s outside the measurements. We then assumed a compactor had supplied a trusted record of where each intact group went. A prototype directory identifies each new file, its old list blocks, their group positions and new starting offsets. For 3.65 GB it required **18,712 bytes** and **228 µs** to assemble and hash in RAM (median of 51 trials). It depends on the old lists remaining available. This excludes validating the mapping, publishing it and resolving the lists. The benchmark checks resolution separately. The SQL reader does not implement this directory and no Iceberg catalog was involved.

### Persistence by itself

| Existing 3,416 lists | Bytes sent | PUTs | Publish | Cold recovery |
|---|---:|---:|---:|---:|
| [Original](put-raw.json) · [reload](get-raw.json) | 200.62 MB | 108 | 10.29 s | 9.90 s |
| [Zstandard level 1](put-zstd.json) · [reload](get-zstd.json) | 26.92 MB | 108 | 6.61 s | 6.72 s |
| [Same compression, up to 16 files per object](packs.json) | 26.91 MB | 10 | 3.39 s | 1.64 s |

These timers start with complete membership lists. The batched run includes two serial publications, the initial 26 files and then the 81 additions. Recovering just the final version used nine HEADs and nine GETs. Loading the first root as a complete description of the second snapshot was rejected. The other formats each published one root for all files. Each row is a single run, so the consistent saving is in operations and bytes.

## When the index is late

All [ten private R2 queries](wire.json) returned the independently expected SQL count and sum. Both engines received the same physical ranges using the external storage adapter. Data bodies were fetched anew. No public URL, deployed Worker, cached data body or native DuckDB HTTP client is involved. We do not control caches within the storage provider.

| Unindexed change | Groups read | Ranges | Data per query | DuckDB | ZeroDuck |
|---|---:|---:|---:|---:|---:|
| No index | 3,416 | 685 | 4,781.13 MB | 143.71 s | 118.82 s |
| 3.65 GB | 2,594 | 533 | 3,658.81 MB | 89.31 s | 130.19 s |
| 1.04 GB | 805 | 189 | 1,106.00 MB | 38.90 s | 31.20 s |
| Current | 60 | 59 | 85.21 MB | 6.81 s | 2.99 s |
| Current, different new-only feature | 2 | 2 | 2.92 MB | 0.31 s | 0.89 s |

The first four rows use the same preselected 10th-percentile feature. The clock includes index lookup when applicable, data transfer, integrity checks, projection, guest IPC, SQL parsing, planning and execution. One observation per engine and condition. The query requests made 2,944 attempts including eight retries, moving 19.27 GB. DuckDB's scan and 1.04 GB case each retried four times. Admission took 16.22 seconds for 107 HEADs and 214 metadata GETs (1.19 MB), once outside query time. The local index was resident.

The current index saved 98.2% of payload. Leaving 1.04 GB uncovered cost 13.0× as many bytes as a current lookup. Leaving 3.65 GB uncovered cost 42.9×. Network variation reversed the direction of a timing comparison. ZeroDuck took 130.19 seconds for the 3.66 GB partial read and 118.82 seconds for the 4.78 GB scan. These runs do not establish an engine ranking.

On [R2 Standard](https://developers.cloudflare.com/r2/pricing/), direct egress is free, so byte savings primarily release bandwidth and time. For a scale illustration, 1 million such lookups with pinned metadata and no retries would use 685 million versus 59 million Class B data requests. At $0.36 per million, the difference is about $225 before allowances and billing increments. Index maintenance, endpoints and compute are separate. These figures are not a bill.

### How typical is the selective result?

[All-feature byte model](traffic.json), using measured physical column lengths and the same range merging rules. This is not additional query timing.

| Matching groups | Features | Mean current read | With 3.65 GB late |
|---|---:|---:|---:|
| 1–5 | 814 | 3.58 MB | 3,645.36 MB |
| 6–100 | 1,761 | 56.65 MB | 3,656.80 MB |
| 101–3,074 | 6,408 | 1,804.86 MB | 3,997.93 MB |
| 3,075–3,416 | 12,321 | 4,753.67 MB | 4,770.52 MB |

Of 21,304 present features, 57.8% occur in at least 90% of groups. A uniformly chosen present feature needs 3.30 GB on average with full coverage. Weighting by frequency gives 4.76 GB, only 0.55% below a scan. Sparse coordinates alone do not ensure that group-level membership is selective.

The [visibility model](exposure.json) uses actual per-file completion times. For a uniformly timed selective lookup within a 3.65 GB update, trusting each verified local file immediately averages 1.86 GB for decoded capture, 2.09 GB for full-column rebuild, 1.96 GB for remote dictionaries, 1.90 GB for local files, 1.53 GB with local persistent workers and 1.28 GB for prepared dictionaries. Waiting for the final manifest keeps each search at 3.66 GB throughout the update. The start and end times differ by method. No query queuing or latency prediction is implied.

## Throughput and freshness

### Whole jobs

One arrival releases every group in the stated change. The [writer traces](writer/) measure the ZeroLang builder and local installation on four guest workers. Replays use a new version number every pass over the same rows, with the complete output checked on every pass. Preloading, final fsync and R2 publication are outside this table. The deadline is the next planned arrival, including one full interval at the end.

| Job size | Arrival interval | Offered MB/s | On time | Worst full install | Groups left at final deadline | Extra time to drain |
|---|---:|---:|---:|---:|---:|---:|
| [1.04 GB](writer/16-job-2.json) | 2 s | 520.82 | 0/8 | 8.93 s | 1,181 | 6.93 s |
| [1.04 GB](writer/18-job-5.json) | 5 s | 208.33 | 7/8 | 6.77 s | 0 | 0 |
| [1.04 GB](writer/20-job-10.json) | 10 s | 104.16 | 8/8 | 2.90 s | 0 | 0 |
| [3.65 GB](writer/25-bulk10.json) | 10 s | 364.65 | 0/4 | 18.84 s | 1,413 | 4.76 s |
| [3.65 GB](writer/24-bulk30.json) | 30 s | 121.55 | 4/4 | 13.38 s | 0 | 0 |

The smaller job starts with its keys preloaded in RAM. The larger one reads decoded keys on the guest disk. The latter has about 5.39 GB of keys and exceeds the 2 GiB preload limit in this 5 GiB guest. An isolated 3.65 GB change through the host shared mount took [41.31 s](writer/01-bulk.json) and [37.28 s](writer/15-repeat-bulk.json). In the first run each worker averaged 42.44 ms fetching a group, 18.62 ms for ingestion including IPC, 1.95 ms to install it and 0.93 ms to spool output. Quoting this as a CPU-only limit would substantially understate the builder's capacity.

### Steady arrivals

The [independent clock](../../census/writer.py) schedules one row group at a time. These rows cover the 1.04 GB region, about 521,500 entries per group, with keys in memory. The first 100/s run used four passes. The rest used eight. Throughput uses elapsed time including all late work. The byte rate represents the corresponding Parquet volume.

| Groups/s | Offered MB/s | Effective MB/s | p95 local delay | Final backlog | Extra drain |
|---:|---:|---:|---:|---:|---:|
| [100](writer/10-ram100.json) | 137.06 | 135.94 | 0.23 s | 5 | 0.25 s |
| [100 repeat](writer/21-repeat-100.json) | 137.06 | 137.06 | 0.49 s | 0 | 0 |
| [152](writer/17-match-152.json) | 208.33 | 208.33 | 1.94 s | 0 | 0 |
| [250](writer/23-ram250.json) | 342.64 | 342.49 | 0.82 s | 3 | 0.01 s |
| [380](writer/19-match-380.json) | 520.82 | 267.62 | 14.75 s | 3,215 | 15.14 s |
| [500](writer/12-ram500.json) | 685.29 | 281.04 | 17.61 s | 4,086 | 17.49 s |
| [500 repeat](writer/22-repeat-500.json) | 685.29 | 584.58 | 3.16 s | 1,300 | 2.09 s |
| [1,000](writer/13-ram1000.json) | 1,370.57 | 400.83 | 11.50 s | 3,180 | 14.71 s |
| [2,000](writer/11-ram2000.json) | 2,741.14 | 431.43 | 15.79 s | 5,025 | 16.27 s |

At 208.33 MB/s, evenly spaced groups reduced p95 from 4.39 seconds in whole jobs to 1.94 seconds. At 520.82 MB/s both schedules fell behind and the smoother run actually drained more slowly. The Mac was swapping during portions of testing. The capacity of a shared host varies, with the repeat at 500/s more than twice as fast. Both still missed their deadlines. One initial 250/s trial had a shell teardown error after a harness edit. It was discarded and rerun. There is no basis for a precise universal cutoff here.

### Four disjoint appends with remote publication

[Four jobs](train.json) added distinct files in order. The input was staged once. Each job read the decoded keys, created new lists, installed them, verified coverage after every file and wrote two index objects and one new root. Each recovery used a fresh checked digest of the complete prefix.

| Data volume | 5-second interval | 15-second interval |
|---|---:|---:|
| 1.14 GB | 2.81 s | 3.39 s |
| 1.23 GB | 4.43 s | 3.53 s |
| 1.25 GB | 3.38 s | 3.82 s |
| 1.17 GB | 3.25 s | 3.95 s |

All eight publications beat their next scheduled arrival and all eight versions recovered. The faster schedule offered 239 MB/s. Variable host load and the small number of appends limit this observation.

### Rolling 1.2 GB jobs

A successful four-job burst gave an optimistic impression. We held 26 files constant and rotated three disjoint 27-file replacements of 1.17–1.25 GB. Each 12-job block reprocessed 14.59 GB. The clock kept running as the previous job finished, including any time waiting for upload acknowledgments. Each job had its own new index objects and manifest. We recovered all 72 manifests and compared each snapshot with the expected concatenation of source memberships.

| Starting input | Interval | Scheduled rate | SQL | Published on time | Median | Worst |
|---|---:|---:|---|---:|---:|---:|
| [Decoded keys](rolling5.json) | 5 s | 243 MB/s | off | 0/24 | 23.45 s | 29.46 s |
| [Decoded keys](rolling5.json) | 5 s | 243 MB/s | on | 0/24 | 19.78 s | 72.61 s |
| [Decoded keys](rolling10.json) | 10 s | 122 MB/s | on | 10/12 | 5.64 s | 10.72 s |
| [Prepared dictionaries](supplied5.json) | 5 s | 243 MB/s | on | 12/12 | 2.02 s | 3.29 s |

The first four blocks ran with SQL off, on, on and off. Their final drain times were 20.19, 67.61, 16.68 and 16.68 seconds. Median service times for the two SQL blocks were 10.40 and 6.59 seconds, excluding queue time. The wide spread makes a small difference between the aggregate medians hard to interpret. SQL does not get credit for improving write performance here. The prepared-dictionary median of 2.023 seconds narrowly missed the predeclared trigger for trying two-second arrivals.

Each loaded block releases one local SQL query after the first 13 of 27 files are installed. The query pins that job's snapshot and reads every candidate or uncovered file. The first five-second comparison provides six observations per arm. Both controls provide three per arm. All 48 queries matched the expected count and sum. The following medians include queue time.

| Input and interval | DuckDB | DuckDB indexed | ZeroDuck | ZeroDuck indexed |
|---|---:|---:|---:|---:|
| Decoded, 5 s | 4.14 s | 1.61 s | 3.61 s | 2.60 s |
| Decoded, 10 s | 1.69 s | 1.24 s | 2.22 s | 1.18 s |
| Dictionaries, 5 s | 1.39 s | 0.65 s | 1.49 s | 1.06 s |

### Repeated 3.65 GB jobs

Here each job starts from the same 81 closed files and replaces the previous 81-file generation, keeping the original 26 files. We intentionally reread and hash every byte, regenerate every list, and publish six new batches plus a new root even when immutable input bytes repeat. This measures repeated work and publication under pressure. Unique Parquet data remains 4.78 GB. The writer and reader share four guest CPUs. At file 40, a query pins the full snapshot including the remaining 41 unindexed files. There is no new upload of the Parquet data. The job schedule is independent of completion. Queries are tied to work progress.

On the [ten-second schedule](bulk10.json) the indexer processed 43.76 GB in 120.37 seconds, 363.53 MB/s against an offered 364.65 MB/s. **Average throughput concealed four missed deadlines.** The first job took 14.00 s. The second did 6.43 s of work after waiting 4.05 s. The third caught up. The last job was still pending at the final deadline. The median service time was 6.78 s. The median delay including waiting was 8.27 s. Median local file reads plus hashing occupied 3.92 s, overlapping a 4.62 s guest round trip. Only 0.83 s elapsed from final local verification to publication at the median. Those medians are not additive.

The [twenty-second schedule](bulk20.json) ran for four minutes including the final window. Its longest wait to start was 12.4 ms. All jobs published on time. These are 12 observations per schedule. The nearest-rank p95 equals the maximum here, so neither run establishes a production latency percentile.

| Interval | Offered | On time | Median lag | Worst | Modeled average with per-file visibility | Wait for full publication |
|---|---:|---:|---:|---:|---:|---:|
| 10 s | 364.65 MB/s | 8/12 | 8.27 s | 14.00 s | 1.43 GB · 232.5 GETs | 3.00 GB · 445.2 GETs |
| 20 s | 182.32 MB/s | 12/12 | 7.98 s | 13.91 s | 725 MB · 141.5 GETs | 1.58 GB · 257.5 GETs |

The last two columns integrate projected ranges over the actual scheduled windows for a uniformly timed query on the same selective feature. Every new arrival resets the 81 files to uncovered. A job finishing late contributes no further coverage to the latest version. These modeled values include quiet time between updates, unlike the [one-shot model](exposure.json). Verified per-file visibility saved an estimated 52–54% of response bytes compared with waiting for the whole remote publication. Full coverage would still be much cheaper at 85.21 MB. The local SQL requests in these timed runs did not incur remote data GETs.

| Interval | DuckDB | DuckDB indexed | ZeroDuck | ZeroDuck indexed |
|---|---:|---:|---:|---:|
| 10 s | 6.62 s | 1.85 s | 2.79 s | 1.58 s |
| 20 s | 5.75 s | 2.22 s | 4.03 s | 2.09 s |

All 24 SQL requests returned the independently expected count and sum. Scans opened 107 files and the partial index picked 67. These medians include queue time but only three queries per cell in fixed rotation. They describe the workload and cannot isolate the effect of engine choice on the writer. The 24 manifests and 144 new index batches were all read back, matched to the expected file versions and verified. The total 87.52 GB of logical replacement work reused 3.65 GB of unique Parquet inputs.

### What the two SQL engines actually did

[96 local SQL queries](native.json), median milliseconds over four rotations per arm on the same Linux volume. These controls select **whole files** and leave native Parquet pruning to each engine. The R2 trials additionally narrow to specific groups. SQL includes parsing and planning. DuckDB stays resident, ZeroDuck starts a new process. The lookup is a resident auxiliary service for both.

| Feature coverage | Files with index | DuckDB | DuckDB indexed | ZeroDuck | ZeroDuck indexed |
|---|---:|---:|---:|---:|---:|
| 1st percentile | 1 | 3,642 | 72 | 5,219 | 134 |
| 10th percentile | 46 | 4,571 | 703 | 2,727 | 1,145 |
| Median | 107 | 8,184 | 6,294 | 4,900 | 3,890 |
| 90th percentile | 107 | 8,153 | 7,954 | 3,843 | 7,274 |
| New only | 2 | 2,139 | 41 | 2,215 | 75 |
| Out of range | 107 | 42 | 87 | 10 | 66 |

The configurations reading the same 107 files are useful noise controls. No index pruning explains their differences. Some early SQL controls overlapped data admission. Native statistics can exclude all groups for the out-of-range key even though the external path conservatively includes all files for an empty candidate mask.

[Interrupted coverage](interruption.json) was checked with both readers. Previously installed entries whose versions no longer match must be treated as unknown. The old root forced all 81 new files to remain eligible. With only the last hit uncovered, the correct two files were still eligible. Both engines returned the exact new-only answer in all four coverage states. This is a controlled missing-root and stale-slot test. It does not simulate loss of the entire host, a split-brain catalog or a corrupt authoritative snapshot.

## What to carry forward

Keep the dictionary handoff next to the writer when available. The matched gain was 6.23× for local installation over row-by-row input. If only the finished Parquet exists, a persistent local worker still avoided 2,584 remote range requests per job. If a job first becomes known after it lands in object storage, verified remote dictionary reads saved 94% of key bytes here. Publishing each verified file locally before the complete root could separately save about half of selective read volume during a stream of replacements. The comparisons have different starting points and the gains cannot be multiplied.

The study used one system, one matrix order, a shared host with variable pressure and a single serial publisher. It reused the private data across replacement versions. It does not measure uploading hundreds of MB/s of new data, processing arbitrary genomics formats, a continuously available server or a live Iceberg integration. The exact-size checks in the benchmark use a trusted reference for every group. A production protocol would need independent length framing and a catalog that pins immutable generations.

The saved studies include 96 local controls, 10 remote queries, eight interrupted-coverage queries and 72 SQL queries during replacements. All 186 agreed with the independent reference. The 96 replacement indexes and eight append indexes were each recovered from private R2. The [audit](../../census/audit.py) recomputes the recorded summaries. The optional full run also checks the source, generated data and modeled population costs. References to unique payloads in these measurements account for about 6.21 GB in the private test prefix, including the 4.78 GB table. This excludes other studies and is not an account-wide storage reading.
