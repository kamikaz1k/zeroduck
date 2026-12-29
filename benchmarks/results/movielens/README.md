# MovieLens secondary indexes

[Reproduce the experiment](../../movielens/README.md) ·
[Decision rules](../../../INDEX-PLAN.md) ·
[Implementation](../../../engine/index/README.md) ·
[Petabyte design](../../../INDEX-SCALE.md) ·
[Private MovieLens on R2](PRIVATE-R2.md) · [Public R2 control](R2.md)

The [private experiment](PRIVATE-R2.md) verified 604 answers on actual R2
reads. In a 64-file burst at 500 simulated changes/s, making index entries
visible while uploading batches of 16 saved 69% of the query bytes compared
with awaiting each upload. The [public control](R2.md) uses DuckDB’s TPC-H
orders file. Both keep remote timings separate from the local results below.

**The same file-level index pays for itself on rare lookups in either
engine.** This is a read-only experiment with independent ZeroLang utilities.
It leaves the released SQL reader unchanged. The important numbers are
within a trial. The experiments vary both the read implementation and how
much information each engine receives.

**Decision.** Keep the shared file index for selective reads and use
row-group membership when most files survive. With identical file
selection, the equal-band comparison reached 1.50× against indexed
DuckDB, below the 2× goal. Switching order just to favor movie searches
would increase storage by 46% and slow searches by user. For a remote
reader, the priority is to keep new entries searchable in memory while
combining durable writes. At 100 updates and 100 cold lookups per second
the [replay model](#spending-fewer-writes-can-increase-reads) estimates
this could avoid 19 MB/s of extra reads compared with hiding updates for
100 ms. This requires recovery from the authoritative commit log.

## Primary result

Both engines use a shared resident external probe on 32 user-ordered
Parquet files. The index represents all 84,432 observed movie IDs.
There is no popularity filter on the index. Values used for development
and the reserved evaluation are disjoint. In the primary experiment a
query reads COUNT and SUM of the doubled rating for an equality, against
one immutable snapshot. All 6,880 returned rows including controls and
warmups matched the source CSV. [Original summary](summary/20-primary.json)
and [recomputed timings and gates](audit.json).

| Held-out population | Files retained | DuckDB | DuckDB + index | ZeroDuck | ZeroDuck + index |
|---|---:|---:|---:|---:|---:|
| 1–5 ratings | 8.4% | 14.45 | 2.68 | 13.89 | 1.65 |
| 6–50 | 41.25% | 15.19 | 6.58 | 14.28 | 5.36 |
| 51–500 | 97.2% | 21.37 | 20.87 | 16.21 | 16.22 |
| 501+, excluding the top band | 100% | 30.79 | 30.99 | 19.03 | 18.98 |
| Top 1% by rating count | 100% | 36.75 | 36.80 | 19.16 | 19.18 |
| Rating-frequency weighted, separate sample | 98.1% | 34.92 | 34.58 | 19.09 | 19.17 |

Times in ms, median over per-key medians. A fresh ZeroDuck process competes
with a resident DuckDB 2.0.1 CLI on the same four guest CPUs. Each request
pays for routing, constructing paths and SQL, binding, planning, execution
and collecting one result row. The files are local and warm. The primary
50 equality keys are ten per band. Eight measured passes rotate through
all engine positions. Ratios below use paired keys. Dividing the separate
medians in the table does not yield a paired geometric mean.

* Rare queries improved **5.09×** in DuckDB (95% bootstrap interval
  4.50–5.75) and **7.39×** in ZeroDuck (6.24–8.76). The rare p95 fell
  from 17.19 to 4.21 ms and 15.70 to 3.12 ms, respectively. The intervals
  describe variation across these queries, not across machines.
* For the two broad bands together, the median overhead was 0.66% and
  0.18% respectively. Both met the 5% limit and both passed the rare-key
  and active-size gates.
* On the equal-band mix, **indexed vs indexed is 1.50× by geometric
  mean and 1.59× by summed time** in ZeroDuck's favor. Giving only ZeroDuck
  the index changes those to 2.41× and 1.92×. This distinction matters
  for anyone assessing a 2× claim. A frequency-weighted draw retained
  98.1% of files. The file index itself saved little under that mix.
* Neither engine dominates. On the primary full sum, DuckDB took 22.50 ms
  and ZeroDuck took 51.22 ms. A mixed IN list took 73.11 ms with indexed
  DuckDB and 78.31 ms with indexed ZeroDuck. File routing cannot remove a
  scan when nearly every file contains a requested value.

## Granularity and the cost of a plan

On held-out 51–500-rating movies, **97.2% of files but 48.75% of groups**
survived. This explains why file discovery alone is insufficient. An extra
per-group tag can identify predicate pages that need no decoding. The
[page experiment](summary/24-pages.json) gave DuckDB a file mask and
ZeroDuck group masks plus page hints. The median mid-band query took
21.39 ms versus 4.84 ms. Across five bands this systems comparison reached
3.26× geometrically and 2.53× summed. The top band retained every group.
Page hints do not by themselves avoid network transfers.

The [SQL-bound file trial](summary/21-bound.json) measured 1.52× indexed
vs indexed geometrically, close to 1.50× with the shared probe. In the
[worker-cap trial](summary/23-capped.json), very few candidate groups can
activate fewer workers. Host variability was visible in absolute timing
across experiments, particularly in trials 22 and 23. Compare pairs inside
each trial. No causal CPU claim follows from changes between trials.

The [matched control](summary/25-ranges.json) gives both engines the same
row-group eligibility. DuckDB receives SQL ranges on file_row_number,
combining equal masks with UNION ALL. ZeroDuck accepts the group masks
directly. Within this trial ZeroDuck was 2.47× faster by geometric mean
and 2.16× by summed time, indexed vs indexed. DuckDB benefited from ranges
on rare IN lists (71.47 to 11.67 ms), while the mid band became slower
(21.91 to 28.03 ms). ZeroDuck went from 73.67 to 6.05 ms on rare IN and
16.73 to 9.13 ms in the mid band. These are different interfaces. A
native DuckDB integration could make a different tradeoff.
[DuckDB preparation diagnostics](planner-u1.json)
on one file found that preparing the range shape still left substantial
execution work. See also the [32-file profile](planner-u32.json). This is
an observation about this SQL encoding, with no DuckDB defect inferred.

## Changing the physical order

The [movie-ordered copy](summary/26-sorted.json) changes what the built-in
Parquet statistics can skip. It also takes about 389 MB instead of 266 MB.
Among the 50 held-out movies the median DuckDB lookup was 3.66 ms on
sorted data, or 1.18 ms with file selection. ZeroDuck took 0.82 and
0.69 ms respectively. Even very popular movies become localized.

This layout moved the cost to the other axis. Without a secondary index,
the median user lookup rose from 3.77 to 32.71 ms in DuckDB and from 0.85
to 17.48 ms in ZeroDuck. If only movie lookups matter, sorting deserves
consideration before adding another index. A mixed workload needs both
directions tested. These comparisons span two runs on the same machine.

## How the held-out controls changed the result

Each row uses all five popularity bands equally. The first two ratios
compare each engine's own scan time with its indexed time. The last two
divide indexed DuckDB time by indexed ZeroDuck time. Larger favors
ZeroDuck in the last two columns. All ratios except the last are paired
geometric means. The shared file index is the primary comparison.

| Control | D / D+i | Z / Z+i | D+i / Z+i | Summed |
|---|---:|---:|---:|---:|
| [Shared files, 32 paths](summary/20-primary.json) | 1.61× | 1.77× | 1.50× | 1.59× |
| [SQL-bound file selection](summary/21-bound.json) | 1.61× | 1.77× | 1.52× | 1.65× |
| [DuckDB files, ZeroDuck groups](summary/22-grouped.json) | 1.64× | 2.57× | 2.43× | 2.12× |
| [Same, cap ZeroDuck workers](summary/23-capped.json) | 1.55× | 2.67× | 2.53× | 2.12× |
| [DuckDB files, ZeroDuck page hints](summary/24-pages.json) | 1.62× | 3.82× | 3.26× | 2.53× |
| [Matching groups, 32 paths](summary/25-ranges.json) | 1.57× | 2.81× | 2.47× | 2.16× |
| [Shared files, movie order](summary/26-sorted.json) | 3.12× | 1.16× | 1.69× | 1.51× |
| [Shared files, 128 paths](summary/27-many.json) | 2.10× | 2.40× | 1.72× | 1.78× |
| [One file, routing bypassed](summary/28-one.json) | 0.99× | 1.00× | 1.32× | 1.42× |
| [Matching groups, one file](summary/29-single.json) | 0.96× | 2.45× | 3.37× | 2.79× |
| [COUNT, shared files](summary/30-count.json) | 1.65× | 1.72× | 1.72× | 2.00× |
| [COUNT, files vs page hints](summary/31-count-pages.json) | 1.67× | 4.63× | 4.33× | 3.40× |
| [Fresh processes, shared files](summary/32-fresh.json) | 1.29× | 1.69× | 5.68× | 4.47× |
| [One CPU, shared files](summary/33-onecpu.json) | 1.79× | 1.92× | 1.24× | 1.45× |
| [One CPU, files vs page hints](summary/34-onecpu-pages.json) | 1.79× | 5.27× | 3.49× | 2.41× |
| [128 paths, files vs groups](summary/35-many-groups.json) | 2.08× | 2.85× | 2.09× | 2.15× |

* **File count.** At 128 paths the two rare-key speedups reached 8.53×
  and 12.22×, while the frequency-weighted sample retained 96.4% of files.
  More files can sharpen pruning at the cost of more opens, metadata
  and remote requests. The one-file bypass had no meaningful gain.
* **Compaction.** On one file, matching group eligibility still gave
  2.26× and 9.80× improvements on rare keys. In the middle band,
  DuckDB's SQL range plan rose from 22.15 to 54.75 ms while ZeroDuck's
  group mask reduced 17.34 to 9.97 ms. The large indexed ratio partly
  reflects the extra work of expressing the filter via SQL.
* **Projection.** Page hints gave ZeroDuck 20.03× over its own rare
  COUNT scan and 1.00× on the top band. The SUM workload also needs
  rating values. No conclusion about remote page transfer follows from
  skipping decode work on local data.
* **Process lifetime and noise.** A fresh DuckDB CLI pays startup for
  every statement. During this control the slowest timed pass took
  3.48× as long as the fastest. That ratio was 2.28× in the COUNT file
  control, 2.00× in the worker-cap trial, 1.51× with group masks on 128
  paths and 1.06× in the primary trial.
  The [audit](audit.json) records pass totals and paired engine ratios.
  Retain all observations. Avoid extrapolating these startup results to
  a resident service.
* **One CPU.** For rare keys on the shared index, DuckDB and ZeroDuck
  took 4.81 and 4.61 ms respectively, improving 8.04× and 9.91× over
  their own scans. This limits the CPU set. The ZeroDuck reader can
  still launch several workers on that one CPU.

## Cost of building and keeping an index

Four passes per variant, same full dataset, medians in ms. The [cost
record](costs.json) includes storage and refreshed-snapshot checks. These
figures use a full publication through a local directory, including
validation and publishing a pointer. Source admission separately reads and
hashes the live data. Retained historical generations are extra.

| Index | Active bytes as % of Parquet | With reusable partials | Full | Append | Compact | Remove | Three changes | Batch once |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| File, binary | 0.26% | 1.58% | 876 | 118 | 132 | 96 | 350 | 123 |
| File, text | 0.26% | 3.09% | 1,504 | 160 | 143 | 109 | 411 | 135 |
| Row group | 1.15% | 5.89% | 4,084 | 324 | 434 | 171 | 935 | 428 |
| Page hints | 2.46% | 16.23% | 16,308 | 1,032 | 1,271 | 485 | 2,785 | 1,399 |

The three-change median is computed per replay, so separate medians
need not add up. Batching skips intermediate work at the cost of more
time spent on fallback scans. The 675,472-byte file index uses 680,315
bytes including the manifest and metadata. The 6.53 MB page index requires more
than 43 MB together with its update cache on this dataset.

With the binary file index and equal bands, mean savings of 4.36 ms per
DuckDB query or 3.82 ms per ZeroDuck query give break-even at 201 and
230 queries per full build, or 29 and 33 per batched refresh. Adding the
full initial admission and one pin raises the initial counts to 401 and
458. With frequency-weighted traffic the estimated full-build break-even
is absent in DuckDB and 2,336 queries in ZeroDuck. Small differences in
that last workload are particularly sensitive to noise.

## Capture before encoding

The [paired construction test](capture.json) supplies the signed integer
column that an upstream writer could already have in memory. It produces
one sorted membership per complete file or group. Each method writes
partials and invokes the same ZeroLang fold. The catalogs were identical
in all twelve pairs and matched independent digests. Times are median
milliseconds from four alternating builds per method, excluding manifest
publication and upstream Parquet writes.

| Complete 32M-row index | Reopen Parquet | Supplied decoded input | Build speedup | Packed summaries |
|---|---:|---:|---:|---:|
| 32 files | 918 | 485 | 1.89× | 3.53 MB |
| 128 files | 2,492 | 453 | 5.50× | 8.29 MB |
| 256 groups | 4,413 | 495 | 8.91× | 12.60 MB |

The supplied-column implementation uses one resident process. The
reopen path launches a fresh grouping reader per unit. Its per-unit setup
cost grows with the number of files or groups. The difference combines
launch, decoding and algorithm costs. This experiment cannot isolate a
Parquet decoding penalty. The raw values occupy 128 MB, almost twice the
compressed movie column. A separate service should receive the 3.53 MB
of summaries for the 32-file layout, if the writer can emit them, saving
roughly 19× in payload compared with rereading that column. The
[petabyte design](../../../INDEX-SCALE.md) explains why these ratios
depend on distinct values per file.

## Changing snapshots during reads

These tests freeze 28 base files and retain eight groups plus the current
0–16 additions. Newly committed versions are visible on schedule even if
the index is late. The trace repeats 512 small additions and 32 compactions.
Each compacted file replaces 16 smaller files and retires the oldest group.
See the [protocol](../../../engine/index/README.md#updating-just-one-file)
and [replay procedure](../../movielens/README.md#follow-a-stream-of-committed-files).

The [merge control](stream/merge.json) ran 68 consecutive snapshots.
Re-folding every cached membership into one complete catalog took 12.22 ms
at the median, including process startup. Loading one cached vector and
installing it in the resident directory took 0.073 ms. The two data
structures have different query costs. The resident version probes each
candidate file, so its update advantage cannot be applied to a global
lookup over millions of files.

| Short run | Changes/s offered | Completed/s during load | Commit to searchable, p95 | Outstanding at stop |
|---|---:|---:|---:|---:|
| [Reopen](stream/r25.json) | 25 | 25 | 36.5 ms | 0 |
| [Decoded](stream/d25.json) | 25 | 25 | 10.5 ms | 0 |
| [Reopen](stream/r100.json) | 100 | 98.75 | 418 ms | 20 |
| [Decoded](stream/d100.json) | 100 | 100 | 7.87 ms | 0 |
| [Reopen](stream/r250.json) | 250 | 100 | 12.78 s | 1,800 |
| [Decoded](stream/d250.json) | 250 | 250 | 16.46 ms | 0 |
| [Reopen](stream/r500.json) | 500 | 110.42 | 28.31 s | 4,675 |
| [Decoded](stream/d500.json) | 500 | 500 | 192 ms | 0 |
| [Summary supplied](stream/c500.json) | 500 | 500 | 7.04 ms | 0 |
| [Decoded](stream/d1000.json) | 1,000 | 997.25 | 234 ms | 33 |

The 500/s reopen workload continued for 29.54 seconds after the twelve
seconds of arrivals. Counting the final drained updates as if they had
finished within twelve seconds would give a false throughput result.

**Freshness has two failure modes.** A file can be newly visible with no
membership yet, or its membership can be superseded while a reader still
holds the old snapshot. Either requires a conservative scan. At 100/s
with decoded input, 157 out of 159 unnecessary candidate occurrences on
250 ordinary indexed lookups were superseded versions. All 157 occurred
after the first seat of an intentionally serialized four-engine comparison.
The delayed reader is a stress case. An immediate query may see far fewer.

The [one-reader lease](stream/pin100.json) reserves the pinned version as
subsequent changes take another physical slot. Across 242 ordinary indexed
reads it had two waiting candidates and zero superseded candidates. The
p95 cost of pinning a snapshot was 6.1 μs, timed separately. No superseded
candidates were needed in the [500/s](stream/pin500.json) and
[1,000/s](stream/pin1000.json) short trials either. New arrivals still
required 29 and 197 extra candidates respectively. Pinning protects the effectiveness
of pruning. Both policies already require exact SQL results and all
unavailable versions must be scanned.

### Two minutes of scheduled arrivals with pinned reads

All times measure the interval from scheduled visibility to acknowledgment
of searchable membership. The writer processes one file version at a time.
Both runs passed the predeclared 100/s target or higher, the p95 lag gate
and the backlog checks. The 500/s run shows why a p95 alone is insufficient.

| Run | Changes | Compactions | Lag p50 | p95 | p99 | Maximum | Peak queue incl. active | Pending at stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [100/s](stream/long100.json) | 12,000 | 705 | 0.38 ms | 9.48 ms | 24.42 ms | 151.49 ms | 16 | 0 |
| [500/s](stream/long500.json) | 60,000 | 3,529 | 0.72 ms | 21.14 ms | 533.79 ms | 1,028.10 ms | 515 | 2 |

At 500/s, 26 updates took more than one second. Two clusters around
9–11 and 113–114 seconds accounted for 1,431 of the 1,571 updates over
100 ms. The largest individual gap included 438 ms preparing one update.
This is wall time, including any scheduling delay. Most affected files were
waiting behind other work. The last two updates finished 0.34 ms after the
arrivals ended. The difference in average queue length between the last
and first thirds was 5.38 files at 500/s and zero at 100/s.

The trace represents 0.735 and 3.676 million newly appended rows/s, 12.86
and 64.32 MB/s of Parquet changes including rewrites, and 1.53 and
7.67 MB/s of membership vectors. These are dataset sizes divided by time.
The builder consumed decoded values from a local replay. Producer and
directory each used at most 8 MiB of resident memory in these runs,
excluding the readers, harness, files and kernel caches.

| Ordinary queries, p95 ms | DuckDB | DuckDB + index | ZeroDuck | ZeroDuck + index |
|---|---:|---:|---:|---:|
| [Stationary](stream/steady.json) | 82.22 | 79.20 | 75.53 | 74.83 |
| 100 changes/s | 88.38 | 79.58 | 73.40 | 73.29 |
| 500 changes/s | 81.40 | 76.43 | 75.17 | 74.25 |

Only complete query cycles enter this table, 216 queries per arm for
the stationary control and 1,026 per arm at each active rate. All 5,196
and 5,276 SQL answers in the two active runs were checked, including
warm-up and latest-file probes. One client rotates the four engines
on a common snapshot while another thread applies changes. Upstream
writes, durable publication, replication and remote I/O are outside
this test. These rates do not size a production ingestion pipeline.

### Reusing index entries when files merge

If a rewrite combines **all** rows of sixteen immutable files into one
without changing any keys, its file membership is exactly the union of
the sixteen memberships. The writer buffers those complete lists and
passes the combined keys to the same ZeroLang builder. All 572 vectors
matched the digest from the original input, including the 32 merged files.
The largest buffer held 226,028 bytes.

On average a merge produced 47.3 KB of membership. It would take 261.3 KB
to reread the compressed movie column, 500 KB to supply the decoded values
or 213.5 KB to fetch the sixteen summaries. The latter saves just **18.3%**
of the compressed payload and can require sixteen requests. With the
summaries already local, as in this experiment, the merge needs **zero
additional source bytes**. The byte comparison uses the measured sizes.
The timed baseline receives decoded values locally. These trials do not
time a remote read.

| Two-minute reuse run | SQL answers | Merge events | Lag p95 | Maximum | Peak outstanding | Pending at stop |
|---|---:|---:|---:|---:|---:|---:|
| [100/s](stream/combine100.json) | 1,372 | 705 | 1,969 ms | 2,835 ms | 284 | 12 |
| [500/s](stream/combine500.json) | 2,304 | 3,529 | 2,264 ms | 3,387 ms | 1,694 | 4 |

All four arms remained correct. Both trials missed the one-second p95
target. The host was under heavy unrelated load, so comparing these
latencies directly with the earlier decoded runs would confound the
algorithm with the conditions on the host.

Only reuse summaries with verified parents and an exact source-to-output
mapping. A split, deletion, key change or incomplete parent requires
rebuilding the affected membership or scanning the uncovered output.
Physical offsets must be obtained again for each new file.

### How much does load on the host matter?

Keep all the original observations. Repeat both methods for two
minutes each with identical executable and fixture hashes. Use decoded
input first at 100 changes/s and reverse the order at 500/s. Record
the host's one-minute load average roughly every ten seconds, including
startup and final drain, separately from the guest timings. The host
has ten logical CPUs. These load samples provide context only.

| Repeat in run order | Load range | SQL answers | Lag p95 | Queue change | Left at stop | Checks missed |
|---|---:|---:|---:|---:|---:|---|
| [Decoded 100/s](stream/repeat-base100.json) | 184–310 | 2,812 | 680 ms | +21.78 | 0 | Growth |
| [Reuse 100/s](stream/repeat-combine100.json) | 281–793 | 1,252 | 1,579 ms | +2.95 | 135 | Lag, remaining work |
| [Reuse 500/s](stream/repeat-combine500.json) | 703–826 | 1,420 | 4,767 ms | +851.30 | 3,015 | Lag, growth, remaining work |
| [Decoded 500/s](stream/repeat-base500.json) | 586–847 | 780 | 58,138 ms | +18,342.70 | 28,670 | Lag, growth, remaining work |

The checks require a p95 delay below one second and fewer outstanding
files at stop than one second of arrivals. The final third of the run
may average at most five more outstanding files than the first third
at 100/s, or 25 more at 500/s. A burst can trip the growth check even
if the writer finishes with no backlog. The decoded 100/s repeat averaged
1.125 files pending initially and 22.9 at the end, despite an empty
queue at the final sample. The reused 100/s repeat finished the last
135 files in 762 ms after arrivals stopped. At 500/s, the reuse writer
needed 4.12 seconds after the end of the scheduled arrivals. The decoded
writer needed another 42.68 seconds. It indexed 31,330 of the 60,000
changes in the original two minutes. Counting the work after the stop
would raise its apparent throughput from 261/s to 369/s.

All **6,264 SQL answers** across these four repeats were correct. The
table below compares p95 read time in milliseconds for ordinary searches
in complete query cycles. During overload a slower client can complete
fewer cycles. The [fixed-time network replay](#what-happens-to-network-traffic-when-the-writer-stalls)
holds the searches and snapshots constant instead.

| Repeat | Queries per arm | DuckDB | DuckDB + index | ZeroDuck | ZeroDuck + index |
|---|---:|---:|---:|---:|---:|
| Decoded 100/s | 540 | 209.59 | 158.14 | 144.72 | 111.10 |
| Reuse 100/s | 216 | 547.26 | 479.23 | 405.50 | 301.99 |
| Reuse 500/s | 270 | 513.65 | 398.80 | 278.69 | 292.11 |
| Decoded 500/s | 108 | 631.17 | 603.09 | 546.14 | 373.38 |

Treat 100/s as a demonstrated local rate under favorable conditions.
The load ranges changed enough to prevent an attribution of the timing
difference to either algorithm. The payload calculation and the
membership checks remain valid independently of these timing differences.

## HTTP payloads on the same 50 held-out movies

The [range experiment](wire.json) measures requests and response body
bytes over loopback. These are arithmetic means per statement within each
band. Cold DuckDB used a new database and its own httpfs implementation.
The other path used a projection cache with known file lengths, a 16 KiB
tail probe, a four-byte header and complete compressed chunks for movie
and rating including dictionaries. The ZeroLang probe provided the masks.

| Ratings | DuckDB MB | DuckDB + files MB | Cache MB | Cache + files MB | Cache + groups MB | Cache GETs, files → groups |
|---|---:|---:|---:|---:|---:|---:|
| 1–5 | 70.51 | 6.93 | 84.18 | 7.16 | 0.97 | 27.0 → 8.1 |
| 6–50 | 71.56 | 30.97 | 84.18 | 34.79 | 6.58 | 132.0 → 45.6 |
| 51–500 | 78.24 | 76.28 | 84.18 | 81.81 | 41.40 | 311.0 → 187.0 |
| 501+, excluding the top band | 85.05 | 85.05 | 84.18 | 84.18 | 80.43 | 320.0 → 308.5 |
| Top 1% | 85.26 | 85.26 | 84.18 | 84.18 | 84.18 | 320.0 → 320.0 |

* **Rare.** File selection cut DuckDB from 32 HEAD and 290.6 GET requests
  to 2.7 HEAD and 24.9 GET on average. Group selection on the staged path
  removed a further 86.5% of the file-selected payload there.
* **Middle.** Coalescing gaps up to 256 KiB cut the mean from 187.0 to
  171.6 GETs while adding about 96 KB. That can help on a high-latency link.
  It made no difference to the rare queries.
* **Repeat.** Immediate DuckDB repeats without file selection transferred
  only 0–0.39 MB on average per band. They still made 32 HEAD requests.
  Caching data and avoiding requests solve different parts of the problem.

All 200 native HTTP DuckDB answers, 100 DuckDB checks on staged files
and 200 ZeroDuck answers on staged files were correct. The adapters do
different work. The ZeroDuck process never issued HTTP requests itself.
There is no S3 latency or throughput result here. These counters exclude
the index, object discovery, request headers, TLS, retries outside the
fixture, and authentication. See [the request budget](../../../INDEX-SCALE.md).

### What is one fewer round trip worth?

The [metadata-only control](wire-metadata.json) filled 32 headers and
footers once, charging 64 GETs and 524,416 bytes. Then it fetched all
selected data chunks again for every statement. The projected group
route averaged **8.1 → 2.7 GETs** for rare keys, even though the payload
only changed from 0.968 to 0.924 MB. For the middle band it went from
187.0 to 124.8 GETs and 41.40 to 40.89 MB. The 32-file fill would pay
back in request count after about 12 rare lookups at these means. A
lazy cache can fill only the metadata it uses.

In all 150 paired cases the savings were exactly two GETs and 16,388
bytes per selected file. The 100 staged DuckDB and 150 staged ZeroDuck
answers were checked again. No cached column data contributed to the
transfer savings. The tails are immutable only for the pinned versions.

### Spending fewer writes can increase reads

The [batch replay](batch-cost.json) uses the exact schedule of two
120-second runs. Every row below averages 380 pinned queries, with the
same 76 per band. The fixture measured the separate projection of all
544 changing objects once. The replay charges those cold ranges to an
uncovered live file only if its key was absent. All extra reads below
are relative to an already complete index for the same snapshot.

| Changes/s | Publish | Uploads/s | Summary bytes omitted | Extra GETs/query | Extra KB/query | p95 extra KB |
|---:|---|---:|---:|---:|---:|---:|
| 100 | At acknowledgment | 100.00 | 0% | 0.09 | 3.64 | 0 |
| 100 | 10 ms | 96.34 | 0.09% | 2.24 | 42.77 | 51.26 |
| 100 | 100 ms | 10.00 | 21.93% | 9.58 | 194.08 | 517.75 |
| 100 | 1 s | 1.00 | 74.92% | 21.77 | 773.14 | 2,114.44 |
| 500 | At acknowledgment | 500.00 | 0% | 1.31 | 27.71 | 184.94 |
| 500 | 10 ms | 94.58 | 9.65% | 6.92 | 133.00 | 437.47 |
| 500 | 100 ms | 9.93 | 66.46% | 19.16 | 527.65 | 1,370.88 |
| 500 | 1 s | 1.01 | 93.60% | 28.34 | 1,448.57 | 3,353.85 |

At 100 changes/s, moving from immediate to 100 ms publication could
avoid 90 uploads/s. At 100 lookups/s it would add about **949 GETs/s
and 19.0 MB/s** in response bodies. At 500 changes/s the same change
could avoid about 490 uploads/s at the cost of **1,785 GETs/s and
50.0 MB/s**. These examples assume the same distribution at the chosen
lookup rate. The price of each operation and the cache hit rate matter.

Each nonempty batch costs one modeled PUT, including the final flush.
Omitted bytes count versions both created and superseded before that
batch becomes visible. Old snapshots still require retained coverage
or a fallback scan of their files. The rolling trace has only eight
completed groups plus up to sixteen current additions, so the penalty
is capped at 24 files. The model omits upload latency, retries, replicas,
cache reuse across queries, recovery and index fetches. A complete
implementation would serve recent entries from memory while it batches
durable changes and rebuilds any holes from the source of truth.

### What happens to network traffic when the writer stalls?

Keep all 380 searches, start times, snapshots and file sizes fixed for
each rate. Change just the time at which each index entry becomes
searchable. The model uses each entry as soon as it is ready. The
extra GETs and response bytes below are relative to full coverage.

| Update timing source | Changes/s | Extra GETs/query | Extra KB/query | p95 extra KB |
|---|---:|---:|---:|---:|
| Original decoded | 100 | 0.09 | 3.64 | 0 |
| Loaded reuse | 100 | 12.18 | 444.70 | 2,242.49 |
| Original decoded | 500 | 1.31 | 27.71 | 184.94 |
| Loaded reuse | 500 | 18.66 | 812.07 | 3,087.50 |
| Decoded repeat | 100 | 4.18 | 122.60 | 703.46 |
| Reuse repeat | 100 | 10.82 | 354.11 | 1,952.25 |
| Reuse repeat | 500 | 23.72 | 1,182.18 | 3,336.17 |
| Decoded repeat | 500 | 29.17 | 1,545.08 | 3,359.38 |

At 100 updates/s, the difference between those first two schedules would
amount to **44.1 MB/s** at 100 cold lookups/s. For scale, avoiding the
compressed movie column on each of 705 merges over two minutes would
save about **1.54 MB/s** if the alternative were to fetch it remotely.
Both of these are scenarios. The runs differed in host conditions and
the decoded baseline used local values. Index lag can outweigh a saving
on the write path even when every answer remains correct.

The 500/s decoded repeat also shows when changing the flush interval
can do little. Immediate visibility **after extraction** would still
cost 1,545 KB per search in extra data. Waiting up to another 100 ms
raises that to 1,557 KB. By that point most of the cost is upstream
of the flush. Bound the age and size of the uncovered data first.

## Validation

* [32 four-way trials](audit.json) produced **283,480 checked SQL
  answers**, including two warm-up passes per trial. The timed ratios
  exclude warm-ups. The public timing tables omit literals and answers.
* The [25 stream experiments](stream/) had 30,920 checked SQL answers
  in total, including the startup test and all overload runs. Each of
  the eight two-minute schedules also drove 380 fixed search times
  under four publication policies in the [traffic model](batch-cost.json).
* The [text](refresh-text.json) and [binary](refresh-binary.json)
  builders each passed 20 snapshot and failure cases with 7,360 answers
  from the four configurations and 184 more from ZeroDuck's SQL binder.
  A movie found only in a new file is a useful test. Before that file
  arrives, an empty candidate mask triggers a conservative scan of all
  31 files. After it arrives, the old index rules out all 31 old files,
  so the external router reads just the new one. This stayed correct
  even with publication interrupted. A damaged catalog forced all files
  back into the scan. The SQL binder requires exact snapshot order to
  prune and otherwise scans everything.
* [14 local ZeroLang proofs](proofs.json) passed with Z3 and Bitwuzla,
  alongside 5,934 concrete examples. A deliberately false midpoint
  contract was refuted. The `mark-candidate` proof starts where a
  matching or unknown file is marked. For any of 256 positions and
  an arbitrary existing mask it proves the selected bit is set, other
  bits are preserved and no byte outside the target byte changes.
  It does not establish that every necessary branch enters this block.
* The [directory check](delta-verified.json) exercised 8,520 commands
  including 1,856 installations and separately rejected 14 malformed
  streams. The [decoded builder](ingest-verified.json) processed 1,414
  frames covering 7,509,788 values and rejected 11 invalid inputs. It
  includes 64 pairs of nullable inputs and merged key lists.
* The [guest regression log](verify.log) includes the static checks,
  CLI admission checks and SQL tests. The [generated layouts](synthetic.json)
  exercise nullable keys, duplicate files, irregular groups and dictionary
  and plain encoding independently of MovieLens.

## Data and scope

[MovieLens 32M](https://grouplens.org/datasets/movielens/32m/) by GroupLens.
See Harper and Konstan, [The MovieLens Datasets](https://doi.org/10.1145/2827872).
The [CSV audit](source.json) counted 32,000,204 ratings from 200,948 users
across 84,432 rated movies, giving 0.189% occupancy. The ratings matrix
is sparse, but a movie may still occur in every row group. Membership
and query correctness use independent calculations on the original data.
No raw ratings, query literals, memberships or row answers are distributed.
The generator, aggregate counts, checksums and de-identified timing
samples are sufficient for local reconstruction and statistical checks.
The [proofs](proofs.json) concern specific instructions and preconditions.
They do not certify the whole reader or an end-to-end storage system.
