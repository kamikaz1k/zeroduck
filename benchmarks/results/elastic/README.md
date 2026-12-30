# S14 and S12 · Private R2, isolated workers and recovery

[Runbook](../../elastic/README.md) · [GET-only timings and recovery](reads.json) · [Earlier R2 checkpoints and controls](measurements.json) · [Audit](../../elastic/audit.py) · [Model and proof limits](../../../verification/scatter/README.md#recovery-model) · [Local S13 controls](../scatter/README.md)

## Read-only worker queries

**Keep worker results off the bucket by default.** An optional coordinator
log on attached disk can survive process death without adding any R2
traffic during a successful query. Saving results remotely is a distinct
policy for a host that might lose its disk.

These tests used Cloudflare R2 and Linux ARM64 VMs on one Mac. ZeroDuck
and DuckDB 2.0.1 used the same external index, projected ranges, batch sizes
and relay. The DuckDB comparison runs partial SQL and merge SQL. Each
complete CSV was checked against a separate reference including row count,
byte count and SHA-256. This comparison measures worker execution under
shared orchestration. It is not a native DuckDB distributed query service.

The **50 indexed timings** matched across 24 CELLxGENE queries,
22 synthetic high-cardinality queries and four logical-scale queries.
They used **1,732 GETs and zero PUTs** for 3,246,009,284 bytes through R2.
The archive also preserves four earlier all-range controls. Including
those, 54 timings used 2,780 GETs and zero PUTs for 10,462,402,210 bytes.
Setup, failure drills and CLI checks are separate.
The minimum free space observed immediately before or after a timed query
was 47.76 GiB on the Mac. Peak native worker RSS was 50,240 KiB on ZeroDuck
and 58,024 KiB on DuckDB. These exclude guest and relay overhead.

The timer starts with a warm worker pool. It includes SQL planning, index
selection, range downloads, local transfers, any per-batch checkpointing,
final merge and CSV validation. Pool startup, acquiring the directory lock
and client delivery are outside the timer. The protocol admits one to four
VMs, two file occurrences per task or four in the logical model, and 4,096
keys in memory for the measured ZeroDuck queries. Maximum spill is 48 MiB
per engine process in the ZeroDuck runs. The host enforces disk guards.

See [the runbook](../../elastic/README.md#when-does-remote-storage-make-sense-for-a-read)
for how this compares with ClickHouse, DuckDB, Trino and Athena.

### Filtered top ten on CELLxGENE

45 physical Parquet files, 1,347,714,137 rows. The filter on feature 2085
selected 40 row groups in 23 files. It read exactly 101,013,714 Parquet
bytes in 38 requests, plus 259,075 index bytes in 10 requests.

| Four warm workers | ZeroDuck | DuckDB | R2 traffic | GET / PUT |
|---|---:|---:|---:|---:|
| Direct replies | 5.61 s | 12.34 s | 101.27 MB | 48 / 0 |
| Attached disk | 5.20 s | 7.01 s | 101.27 MB | 48 / 0 |
| All ranges, direct replies, one sample | 263.23 s | 242.56 s | 3,602.75 MB | 506 / 0 |
| Earlier R2 checkpoints | 9.60 s | 9.61 s | ~102.09 MB | 72 / 33 |

The index avoided **97.2% of R2 bytes and 90.5% of requests** relative
to the full-range controls on both engines. Indexed cells show the
median of three. Direct ZeroDuck took 13.85, 5.61 and 5.13 s.
DuckDB took 12.61, 12.34 and 8.55 s. Attached disk timings varied too.
Some of the fastest runs came late in the session. The earlier experiment
ran at a different time. The network savings are repeatable in these
trials. The latency spread precludes a reliable speedup claim.

The direct and attached-disk variants saved **57 requests** relative to
using R2 for every assignment, result and checkpoint. The ZeroDuck
replies totaled just 1,660 bytes including envelopes. Most of the cost
of remote recovery here is the number of trips. Optional local
checkpoints wrote about 12.4 kB of file payloads on ZeroDuck and 10.6 kB
on DuckDB. A missing key needed one 471-byte GET, no worker batches and
zero PUTs in both modes. The rare key needed six GETs for 2.61 MB.

**Routine comparisons now run indexed queries only.** The default is
one pair for a miss, one for a rare key and one for the top ten.
Using the saved byte counts this costs about 208 MB. Estimate a scan
baseline using `--plan-only --scan` or reuse the archive. The metadata
plan on a local copy predicted **498 Parquet reads and 3,602,538,986
bytes**, exactly matching the data component of the recorded scan. With
the index it predicted **38 and 101,013,714**. Neither estimate accessed
Parquet. Local and R2 index page sizes differ slightly. Plan estimates
exclude retries and cannot predict elapsed time.

### One million groups on synthetic Parquet

The query returns 1,048,577 groups from 16 synthetic files. All four
indexed and full-scan controls read 5,440,049 Parquet bytes. The index
added 2,798 bytes, and the full-scan control still needed 2,684 bytes of
inventory. Here the size of worker replies matters.

| Four warm workers, indexed | ZeroDuck | DuckDB |
|---|---:|---:|
| R2 bytes with direct replies or disk checkpoints | 5.44 MB | 5.44 MB |
| Earlier R2 checkpoints, raw | 39.04 MB | 24.23 MB |
| Raw replies over local pipes | 16.78 MB | 9.37 MB |
| Compressed replies over local pipes | 1.84 MB | 2.38 MB |
| Direct, median of three | 3.77 s | 3.39 s |
| Direct with compression, median of three | 3.25 s | 3.25 s |
| Attached disk, median of three | 3.30 s | 3.43 s |

The new default reduced R2 bytes by **86% for ZeroDuck and 78% for
DuckDB** versus the earlier raw R2 exchange. Each engine made 19 GETs
and zero PUTs. Worker traffic still exists. If those workers read R2
independently from different hosts, add the 15,302-byte assignments
and replies once. The ZeroDuck payload estimate is 22.24 MB uncompressed
or 7.30 MB compressed. For comparison the selective top ten sends
402,848 bytes of assignments and 1,660 bytes of ZeroDuck replies.
These estimates exclude network headers, receipts and the client CSV.
They are not measurements on independent hosts.

### Same 64 matches in a 1.009 PB logical layout

The model reuses **three physical objects** across 12.5 million logical
positions. Both engines fetched 368,921,088 Parquet bytes in 64 GETs.
With nearby matches, 10 index GETs added 178,114 bytes. With scattered
matches, 121 added 9,719,275 bytes. Each run used four workers and an
index window of six. The nearby runs took 38.34 s on ZeroDuck and
37.66 s on DuckDB. The scattered runs took 40.00 and 20.16 s. These
are single observations. This tests addressing and input selection,
not a physical PB scan.

### Recovery on an attached disk

The [drill](../../elastic/disk_recovery.py) used a separate small synthetic
pin with 12 file occurrences. A coordinator holding the directory lock
excluded a second owner. The first process received all six replies but
confirmed only four before SIGKILL. It emitted zero CSV bytes. Its scratch
was discarded. The replacement used the same directory, verified the old
prefix, recomputed two batches and returned the correct winner `42,48`.

| Invocation | Index bytes | Parquet bytes | GETs | PUTs |
|---|---:|---:|---:|---:|
| Killed coordinator | 9,144 | 78,818 | 29 | 0 |
| Restart from that disk | 9,144 | 1,440 | 20 | 0 |
| Replay of completed query | 9,144 | 0 | 15 | 0 |

Restart took 1.68 s with warm worker VMs. It avoided 98.2% of Parquet
bytes on this skewed fixture. The two remaining batches were unusually
small. In total, the interrupted run and restart read 98,546 bytes
versus 87,962 for a single clean run. A completed replay launched no
worker VMs. A truncated head, receipt page or committed reply each
stopped replay before publication. In a separate default-mode query
a lost acknowledgement, a killed worker and a withheld range caused
three retries and 154,806 Parquet bytes for one correct answer.
The experiment tested process loss on one Mac with a surviving disk.
It did not test failover across machines or after loss of that disk.

## Earlier R2 checkpoint experiment and single-reader controls

The following **84 timings** include 72 isolated queries that wrote to
R2, plus 12 single-reader controls. This historical exchange required
an explicit durable job. Its results remain available to quantify the
tradeoff. The worker mode described below is separate from today's
read-only default.

**The direct reader won on the selective query.** Four isolated workers
nearly halved ZeroDuck's time compared with one isolated worker. The direct
reader already overlaps downloads and avoids the remote work queue.
The main reason to use the experimental path here is recoverability.

All 84 measured answers matched their independent DuckDB 2.0.1 reference,
including the complete CSV digest, byte count and row count. The study ran
on December 30, 2026 with real private R2 and separate Linux ARM64 VMs on
one Mac. No Lambda function, EKS pod or second physical host took part.

### What each earlier comparison includes

| Study | Timings | What changed |
|---|---:|---|
| Worker count, index and layout | 44 | 24 physical CELLxGENE, 12 high-cardinality and 8 logical PB runs |
| Existing direct reader | 12 | Two indexed queries, two engines, three runs each |
| Result encoding | 16 | Four-worker A/B pairs on small and large intermediate results |
| Concurrent index reads | 12 | Four-worker pairs with one or up to six inventory pages in flight |

The timed worker path starts with a warm pool. It includes saving the job,
SQL planning, index reads, all Parquet ranges, task uploads and downloads,
partial SQL, results in both directions, checkpoint records, the final
native merge and verification of the output spool. The clock stops before
sending CSV to a user. Startup of Wrangler, VM creation and campaign setup
are separate. Each VM ran one worker on one CPU. The planner and final
merge ran in the existing ARM64 research guest. The Mac relayed object
requests. For seven four-VM pool starts the slowest guest took a median
4.51 s and ranged from 4.22 to 20.19 s. This is a local boot measurement.

The DuckDB worker control uses the **same external ZeroDuck index, range
selection and delivery protocol**. It runs equivalent DuckDB SQL per task
and DuckDB SQL for the final merge. The direct DuckDB path executes the
original SQL once over staged projections. Neither measures stock DuckDB
discovering an external index automatically. The reference is a separate
whole-input calculation. The [direct study](../remote_stream/README.md)
explains the PB model's multiplicity oracle.

**Network amplification** equals all measured R2 request and response body
bytes divided by the selected compressed Parquet range bytes for that path.
This includes the index, both trips for task descriptions and intermediate
results, the 37-byte envelope per result per trip and the durable job log.
For a miss the ratio is undefined. Counters are measured at the local
Wrangler connection. They exclude headers, protocol retransmissions,
VM pipes, Wrangler startup, client delivery and physical billing.
Across the 84 timings the harness counted **18.23 GB, 7,320 reads and
2,398 writes**. This excludes fixture publication and failure drills.
The audit found no retry in the 84 regular timings. Trials with injected
failures have their own counters.

### 45 physical files · CELLxGENE

One immutable Iceberg v2 snapshot with 1,347,714,137 rows in 1,439 row
groups. It occupies 3,603,055,378 bytes. The worker profile used two files
per task and up to 4,096 in-memory groups. All paths use the same source.

```sql
SELECT cell_id, COUNT(*) n FROM t
WHERE feature_id=2085 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10
```

| Path | ZeroDuck | DuckDB | R2 body bytes per query | GET + PUT |
|---|---:|---:|---:|---:|
| Direct, indexed | 4.57 s | 5.07 s | 101.27 MB | 48 + 0 |
| One isolated VM, indexed | 18.75 s | 19.43 s | 102.10 MB | 72 + 45 |
| Two isolated VMs, indexed | 11.66 s | 13.16 s | 102.09 MB | 72 + 36 |
| Four isolated VMs, indexed | 9.60 s | 9.61 s | 102.09 MB | 72 + 33 |
| Four isolated VMs, all ranges | 142.00 s | 137.66 s | 3,604.38 MB | 552 + 58 |

Indexed times are medians of three. The full-range controls are single
samples. Bytes in this table are the ZeroDuck sample nearest its median.
The two engines have different intermediate encodings. All indexed paths
select 40 groups in 23 files, 38 data requests and 101,013,714 data bytes.
The index avoided **97.2%** of total transfer relative to the all-range path
for each engine. The four-worker multiplier was **1.011×**.

The extra 57 requests compared with direct execution comprised 12 task
uploads, 12 task reads, 12 result uploads, 12 result reads and 9 progress
writes. The latter were one job, six head updates and two receipt pages.
The direct path can issue six downloads concurrently. The isolated pool
serializes reads within an individual task and waits at each checkpoint.
The timings combine all of these differences.

A rare feature (`6975`) touched one group and took 2.73 s on one isolated
ZeroDuck worker and 2.94 s on DuckDB. The direct medians were 0.79 and
1.00 s. A missing feature (`-1`) took one index read and three writes per
job, about 2.4 kB, zero worker batches and zero Parquet bytes. Both returned
`0,NULL`. The isolated rare and missing runs are single samples.

### 1,048,577 result groups · traffic can exceed the input

Sixteen real synthetic files, 5,447,057 bytes, 1,048,608 rows. Each has
65,536 unique keys, a shared key and a filtered row. Every group qualifies.
Both indexed and all-range paths read 5,440,049 Parquet bytes. A direct
DuckDB scan and a separately generated ordered result agreed on all
9,374,656 bytes of the final CSV.

| Four warm workers | Uploaded partials | Downloaded partials | Total | Amplification | Time |
|---|---:|---:|---:|---:|---:|
| ZeroDuck raw | 16.78 MB | 16.78 MB | 39.04 MB | 7.18× | 5.85 s |
| ZeroDuck compressed | 1.84 MB | 1.84 MB | 9.17 MB | 1.69× | 4.22 s |
| DuckDB raw | 9.37 MB | 9.37 MB | 24.23 MB | 4.45× | 5.51 s |
| DuckDB compressed | 2.38 MB | 2.38 MB | 10.24 MB | 1.88× | 4.79 s |

These are medians from the separate alternating encoding experiment,
three runs per cell. Every path made 35 reads and 22 writes. The transport
hashes of **decoded** partials matched within each engine, including small
results in the one-pair selective control. ZeroDuck's fixed-width binary
was larger than DuckDB's CSV on these small integers. Repeated bytes in
the binary compressed particularly well. Total savings were 76.5% and
57.8% respectively. The small-result control saved under 0.01% for either
engine. Compression remains optional.

The original raw scaling trials took 14.45 / 8.88 / 5.86 s on ZeroDuck
and 14.42 / 8.09 / 5.72 s on DuckDB at one, two and four VMs respectively.
One and two VMs have one sample each. Four VMs have three. Forcing all
ranges at four VMs took 5.56 / 5.92 s in one additional pair. With
everything selected there was no Parquet saving. ZeroDuck spilled on
both sides of the exchange. Its largest worker spill area was 4,194,672
bytes and the final merge peaked at 33,557,008 bytes.

### 1.009 PB logical table · same ranges, different placement

This [existing capacity fixture](../remote_stream/README.md#a-logical-petabyte-with-80-mb-files)
repeats **three** physical Parquet objects across 12.5 million logical
file positions. It represents 84 trillion rows. It is neither a full PB
upload nor a physical PB scan. Every measured query selected one group
in each of 64 file positions. Result reuse was disabled. Each read
368,921,088 Parquet bytes in 64 requests and returned all 1,024 counts.

| Placement | VMs | ZeroDuck | DuckDB | R2 bytes, ZeroDuck | GET + PUT |
|---|---:|---:|---:|---:|---:|
| Nearby | 1 | 38.84 s | 44.48 s | 370.52 MB | 106 + 59 |
| Nearby | 4 | 16.52 s | 16.89 s | 370.52 MB | 106 + 41 |
| Scattered | 1 | 45.56 s | 55.11 s | 380.06 MB | 217 + 59 |
| Scattered | 4 | 27.54 s | 27.01 s | 380.06 MB | 217 + 41 |

One observation per cell, four files per task. The file placement changed
directory cost from 10 reads / 178,114 bytes to 121 reads / 9,719,275
bytes. The four-VM ZeroDuck multiplier moved from 1.004× to 1.030×.
The two scans shared counts and physical ranges but used **different**
ordinal and mask digests. The audit checks each against its prior plan.

**Separate window experiment.** With four VMs, fetching up to six independent
inventory leaves together kept the same request count, planned bytes and
decoded results. For the scattered case, mean wall time spent on the index
and range selection fell from 9.22 to 7.08 s across four pairs, two per
engine with order reversed. The complete query won only two pairs. Means
were 35.74 and 35.01 s. Network variability dominates that difference.
The nearby control reached just one pending leaf with either limit.
`--index-window 6` is available for experiments. The default is one.
Selection time includes the root and the planner's work obtaining batches.
It excludes worker waits. Adding the durations of parallel GETs would
overstate this time.

### Earlier failure drills outside the timing grid

The small synthetic fixture has twelve occurrences, including a repeated
file, mandatory scans and a winner that individual workers could discard
prematurely. The second version changes one file. A private test pointer
moved between already-published pins. It was independent of Iceberg.

* **Coordinator SIGKILL.** Four confirmed batches survived. Two other
  results had arrived but lacked confirmation. The replacement repeated
  those two and fetched 1,440 of 78,818 Parquet bytes. That fraction is
  specific to this skewed fixture. The original coordinator transferred
  147,432 total bytes and the replacement 43,856, including control data.
  Recovery on a warm pool took 3.29 s, excluding replacement boot. The
  original pin returned key 42 with 48 rows. A new query saw key 11 with 200.
* **Competing owners.** One of two conditional writes won. A repeated
  request with identical bytes was confirmed by readback. A superseded
  coordinator lost the final write after its private merge and released
  zero CSV bytes. A third owner recovered all six compressed results.
* **Worker loss.** The harness discarded a reply after upload, killed a VM
  before its first range and withheld a range response. Nine attempts for
  six tasks produced a single correct result. A damaged checkpoint and a
  damaged partial separately stopped replay with zero CSV bytes.
* **CLI replay.** The initial compressed run sent and received 148,374 bytes.
  Replaying its finished job used 14,338 bytes with no Parquet reads,
  writes or worker launches. The two CSVs were identical.

### Limits on the earlier evidence

The workers ran with one CPU and a 768 MiB VM limit each. The largest
native worker RSS was 44,768 KiB on ZeroDuck and 58,056 KiB on DuckDB.
The largest native final merge RSS was 2,720 and 138,124 KiB respectively.
Mac driver process high-water RSS reached 182,880 KiB. It can cover more
than one query in the same campaign. These values exclude runtime,
Wrangler and VM overhead. They are not simultaneous whole-system peaks.

The smallest before/after disk observation on a timed isolated run was
50.25 GiB free. Admission required at least 28 GiB. Scratch was RAM-backed
in each worker. The original persistent VM root remained about 5.3 GiB
physically allocated. The isolated VMs were removed after each pool.

These experiments demonstrate bounded, explicitly resumed jobs on a
retained snapshot. They leave automatic failover, object reclamation,
independent machines, deployment cost, general distributed SQL and
whole-reader proof open.
