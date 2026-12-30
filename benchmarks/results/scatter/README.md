# S13 · One query across local workers

[Reproduce](../../scatter/README.md) · [Revised worker](measurements.json) · [First run](initial/measurements.json) · [Generated cases](qualification.json) · [Proof receipts](proofs.json) · [Delivery model](../../../verification/scatter/README.md)

**One to four readers cut the median from 442 to 207 ms** on a selective
CELLxGENE query. DuckDB with the same index took 354 ms at four CPUs.
The first build measured 290 vs 261 ms at four CPUs. Timing order changed
across runs. A single query on a busy Mac with variable disk pressure gives
no general ordering of the engines.

## CELLxGENE · 44 timed answers on the revised worker

One pinned Iceberg v2 snapshot on local disk. The 45 distinct Parquet files
contain 1,347,714,137 rows in 1,439 row groups and occupy 3,603,055,378 bytes.

```sql
SELECT cell_id, COUNT(*) n
FROM t WHERE feature_id = 2085
GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 10
```

Median wall time in milliseconds. Each column sets a shared CPU affinity
for the entire job. For the first four paths the number of readers equals
the CPU count. For the last path it is DuckDB's thread setting.

| Path | 1 CPU | 2 CPUs | 4 CPUs |
|---|---:|---:|---:|
| ZeroDuck with index | 442.4 | 258.2 | 207.1 |
| DuckDB with shared index | 541.2 | 454.8 | 354.4 |
| ZeroDuck, stage all ranges | 14,519.8 | 17,575.9 | 7,935.2 |
| DuckDB, stage all ranges | 13,226.0 | 10,681.1 | 8,548.9 |
| DuckDB, original SQL over all original files | 4,684.5* | 7,195.5 | 1,149.2 |

\* Two samples for direct DuckDB on one CPU. Every other cell has three.
We stopped the final direct control to protect host disk space. The
virtual disk showed 500 GiB free while the Mac had about 7 GiB. Temporary
writes had expanded the guest disk image. Freeing files in Linux did
not return all those blocks to macOS. We preserved the named benchmark
volume, recreated the disposable guest and verified its restored files.
The two smaller studies below ran after that recovery. The dashboard
shows the two runs separately and exposes every individual timing.

The revised worker took 179.5, 267.6 and 207.1 ms at four CPUs with
the index. DuckDB took 604.0, 222.4 and 354.4 ms. Treat these as local
observations. The all-range paths are sensitive to disk load. ZeroDuck
with two readers ranged from 7.76 to 31.33 seconds on that path.

| Measured local input or output | Indexed | All ranges |
|---|---:|---:|
| Files / row groups | 23 / 40 | 45 / 1,439 |
| Parquet range bytes | 101,013,714 | 3,602,538,986 |
| Index bytes | 257,249 | 214,619 |
| Data / index reads | 38 / 10 | 498 / 8 |
| Tasks, up to four files each | 6 | 12 |
| Total serialized task bytes | 400,187 | 795,423 |
| ZeroDuck partial bytes | 928 | 1,216 |

The index cut total planned input bytes **97.19%** versus the matched
all-range path. This compares two local access patterns. There was no network
transfer. The unassisted DuckDB baseline can use Parquet statistics and
column pruning. It avoids the projection writes and repeated worker startup
in the matched controls. Its input bytes were not metered.

## File placement · 38 timed answers

The [capacity generator](../../remote_stream/capacity.py) created a new
local directory with 12,500,000 positions, 175,000,000 row groups and
1,008,823,087,500,000 **logical** Parquet bytes. Three real Parquet files
totaled 242,117,541 bytes. The publisher checked all positions and masks.
The independent DuckDB oracle weighted the three original files by their
multiplicities and also checked the result against a closed form. No full PB
scan, upload or cloud deployment took place.

Both lookups touch 64 groups in 64 files. The result is the same 1,024
counts. There are 32 batches of two files, 368,921,088 data bytes and
525,824 bytes of ZeroDuck partials. Staging used a 64 MiB memory-backed
temporary directory for sparse projections. The local object files were on
disk. Compare placements within this test.

| Indexed path · milliseconds | 1 CPU | 2 CPUs | 4 CPUs | Index reads | Index bytes |
|---|---:|---:|---:|---:|---:|
| ZeroDuck nearby | 597.9 | 335.8 | 233.5 | 10 | 175,935 |
| ZeroDuck scattered | 707.2 | 387.4 | 315.3 | 121 | 9,692,956 |
| DuckDB nearby | 1,506.9 | 938.2 | 537.4 | 10 | 175,935 |
| DuckDB scattered | 1,680.1 | 1,047.4 | 620.7 | 121 | 9,692,956 |

These 36 measurements plus an absent-key check for each engine on four CPUs
all matched. The absent case opened no Parquet and launched no worker tasks.
The coordinator high-water mark across the two indexed ZeroDuck placements
was 52,788 KiB or less. This excludes the other processes. There is no
timing here for staging 1 PB, nor evidence of sustained multi-host throughput.

## High cardinality · four timed answers

All 4,097 physically different synthetic files qualify. A single four-CPU run
of each path checked all 1,048,833 output groups, **9,377,218 CSV bytes**, in
DuckDB order. Workers processed up to eight files per batch. With the index,
ZeroDuck took 2.92 s and the matched DuckDB control 8.59 s. With all ranges
they took 2.74 and 6.39 s. Use this sample as a spill and correctness check.

The 513 batches produced 16,814,144 bytes of native partials from 5,956,884
bytes of compressed ranges, **2.82 times the input**. Serialized task
descriptions added 3,153,322 bytes. Only eight tasks were outstanding at
once. A cap of 128 live keys forced 8,707 initial runs in the workers and
8,199 in the merge. The final merge peaked at 33,652,832 scratch bytes.
A remote scheduler needs to estimate intermediate traffic as well as
Parquet reads. For a high-cardinality query, sending everything to one
gatherer can become the limiting step.

## Which worker ran?

The [initial run](initial/measurements.json) contains 87 answers with
[its own binary identities](initial/proofs.json). The first round
overlapped a short fixture check. That worker inherited a 1,284 MiB
reservation for string grouping. Only integer grouping is supported.
Skipping that reservation left 660 MiB for the fixed private mappings.
The [revised run](measurements.json) contains 86 completed answers.
All matched their references. No sample from the first run fills a gap
in the second. The change was for portability. These trials cannot
isolate its effect on speed.

The [isolated replay](isolation.json) checked 13 synthetic tasks through
the command and the imported handler. Both returned the same partial bytes,
lengths and counters as the local worker. This non-root, network-disabled
Apple container used the `--memory 768m` setting. Linux reported 884,088 KiB
of guest memory. Separate Linux process tests enforce exact virtual address
limits of 512 and 768 MiB. None of these values is a Lambda sizing guarantee.

## Timing and correctness boundaries

- **Engines.** DuckDB 2.0.1 CLI and ZeroLang ARM64 executables. On matched
  paths the same planner, footer projection, range checks, task boundaries,
  CPU set and snapshot feed both engines. ZeroDuck merges binary state.
  DuckDB uses one CLI process per batch and a SQL aggregation over typed
  CSV. DuckDB uses a 256 MiB memory setting per process. Its internal spill
  is not measured. Its 32-process overhead in the PB model can dominate.
- **Clock.** Includes query planning, SQL parsing, worker launch, range
  checks and local staging, reading, aggregation, merge, full CSV consumption
  and hashing. Excludes VM and host interpreter startup, preflight,
  fixture creation, index construction and terminal display. The direct
  control starts at CLI launch on a separately enumerated file list.
  No cold-cache guarantee. Random order seeds and every duration are in
  the archive. Initial CELLxGENE measurements preceded extra host-side
  validation of the delivery envelope and plan totals.
- **Resources.** Individual peak RSS samples include process startup and
  may reflect inherited pages. They cannot be added to infer simultaneous
  residency. Request and partial sizes measure serialized bodies, excluding
  receipts, headers and cloud transport overhead. Retries occurred only
  during the separate correctness suite.
- **Scope.** These are local CPU and storage trials. The
  [earlier real R2 results](../remote_stream/README.md) used a serial
  ZeroDuck reader. The 4,096-file Iceberg admission cap and durable
  multi-host ownership are independent gaps. No full TPC-H query or
  general distributed SQL claim follows from S13.

[The offline auditor](../../scatter/report.py) checks the exact trial grid,
worker and planner digests, resource ceilings and all answers against the
[earlier independent references](../remote_stream/measurements.json).
A second check compares the sequence of file ordinals, object identities
and row-group masks. The 185 generated comparisons cover every pool
width from 1 through 16 and include five retries, changes to
the published pin, duplicate deliveries, damaged frames, NULLs and forced
spill. The [verification notes](../../../verification/scatter/README.md)
describe the separate proof limits.
