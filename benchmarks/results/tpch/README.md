# Can a small reader use a very large index?

**29 December 2026 · Local TPC-H-derived experiments**

See the later [worker-pool study](../analytics/lineitem.md) for Q1 and
Q6 and the [local two-table study](../analytics/local.md) for Q1, Q6
and Q12. This page covers the separate part-key lookup and modeled scale.

[Reproduce](../../tpch/README.md) · [Two-run summary](summary.json) · [Lance comparison](lance.json) · [Exact read trace](window-reads.json) · [Next tests](../../../TPCH-PB-PLAN.md)

**Yes, for a bounded set of files.** A ZeroLang SQL reader used a list of
64-bit group identifiers to find part 15 in **38 of 1,024** real Parquet
files. It returned all 41 rows' contribution to the sum, **1,020,236.15**.
Replaying the same binder in an emulator showed eight local index reads
totaling **148,144 bytes**. This includes the map from IDs to the supplied
paths. The result still depends on the caller supplying those 1,024 paths
and the correct version. Discovering the relevant subset of a remote lake
remains open.

The real input was the [323,367,421-byte SF1 reference](sf1-reference.json).
Only LINEITEM was used for the lookup timings. A separate sparse directory
reached the depth of an estimated 59 TB index. All new data stayed local.
We made no requests to R2 and generated no physical petabyte.
These tests support no official TPC-H performance claim.

## Where Lance helps

A secondary index answers “which groups might contain this key?”.
Both [Lance](https://lance.org/format/index/) and the experimental ZeroDuck
format could hold all of these answers. We wrote a separate Lance dataset
containing only the part key and its locations, then created a scalar B-tree
on the key. The Parquet stayed where it was. We verified the entire mapping
in both layouts and checked the returned file lists against all nine lookups
per layout by rerunning the original predicate in DuckDB.

| Same membership information | ZeroDuck test file | Lance table including B-tree | Lance difference |
|---|---:|---:|---:|
| 49 files, 200,000 keys, 4,487,567 memberships as 64-bit masks | 3,260,928 B | 2,508,465 B | 23.1% smaller |
| 1,024 files, 200,000 keys, 5,913,900 memberships as lists of 64-bit IDs | 65,820,736 B | 22,184,446 B | 66.3% smaller |

The Lance totals count all files in the freshly created table, including
metadata and transactions. The B-tree alone took 849,331 bytes on each.
The large ZeroDuck file stores uncompressed aligned lists, four forced
directory levels and a local ID map. Both sides assume a trusted manifest
with the paths. Neither table is a tuned storage baseline. A separate
full LINEITEM conversion to Lance with a B-tree took 352,855,914 bytes.
It served as an independent check and is unnecessary for the side table.
No comparison of Lance latency, remote bytes or build speed follows from
these sizes. See the [test](../../tpch/lance_control.py) and [versioned results](lance.json).

**The differentiator to pursue is snapshot handling for existing Parquet.**
Lance tracks [indexed and unindexed fragments](https://lance.org/format/index/)
inside its datasets. An external Iceberg snapshot can add files before
their entries exist in a Lance side table, or replace files still listed
there. Registering a Lance table in an [Iceberg REST
catalog](https://lance.org/format/namespace/supported-catalogs/iceberg/)
doesn't establish that correspondence. Our test supplied it explicitly.
A reusable adapter must derive the changes, verify coverage, translate the
locations and apply the original SQL and delete semantics. This is work
to finish for either storage backend.

The [file-count and grouping tests](EXECUTION.md) separately exercise
current limits and a DuckDB control with constrained memory.

## Four local query modes

One warm-up round, eight measured rounds, two complete runs. Cells are
**sum of per-query median milliseconds** for run A / run B. Lower is better.
These two back-to-back runs used the final common driver across all three
layouts. Timings from earlier development builds and subsets varied more.

| Layout and lookup count | ZeroDuck scan | ZeroDuck indexed | DuckDB scan | DuckDB indexed |
|---|---:|---:|---:|---:|
| SF1, 49 full-width files, 9 | 94.76 / 94.12 | 71.14 / 70.53 | 157.11 / 156.09 | 113.35 / 114.26 |
| Same SF1 rows, 1,024 two-column files, 9 | 59.20 / 59.25 | 10.95 / 10.69 | 379.86 / 383.15 | 70.25 / 70.27 |
| Modified keys, 64 two-column files, 12 | 14.73 / 14.64 | 11.47 / 11.57 | 46.50 / 45.94 | 28.52 / 27.74 |

All **1,920 timed answers** passed counts and exact decimal sums, including
empty sums. The [timer](../../tpch/measure.c) rotates query and engine order.
It compares the same SQL shape in all four modes.

```sql
SELECT count(*), sum(l_extendedprice) FROM t WHERE l_partkey = 15;
```

- The Linux ARM64 guest used CPU affinity 0–3. DuckDB 2.0.1 ran in a warm
  CLI process with four threads. Each ZeroDuck query started a new process.
  Timing includes parsing, planning, file access and the answer. ZeroDuck
  includes process startup and exit. No timed query invokes Python.
- Both indexed modes use the same ZeroDuck data. ZeroDuck binds the SQL,
  walks the index and chooses paths inside its test binary. For DuckDB,
  the harness asks a warm ZeroLang probe for masks or IDs and constructs
  a literal file list. On the larger layout this includes the local map
  read. It times the lookup and list construction. This measures external
  file selection, with no native DuckDB secondary index on Parquet.
- Compare indexed with scan **within a row and engine**. Layouts differ in
  column count, file size, encoder and opportunities for normal pruning.
  One cold cache was never guaranteed. First-file schema binding and
  Parquet/footer reads are additional to the candidate counts.
- Full records are in [A](queries.csv) and [B](repeat/queries.csv).
  Only the external DuckDB probe has a separate clock. A zero in the
  probe column for ZeroDuck means the cost is inside elapsed time.

## Why more files changed the result

The original 6,001,215 rows live in [49 files](input.json) totaling
205,487,847 bytes. Splitting just the same two columns into [1,024
files](window.json) took 59,998,447 bytes. File order, keys, prices and
sums were preserved. The 1,024-file variant stresses file opens and
selection. Its tiny files are deliberately unlike production lake files.

The eight positive keys selected **246 of 8,192** file occurrences.
A ninth, absent key retained all files to preserve SQL empty-set semantics,
giving **1,270 of 9,216** in total. The index saved about 82% of measured
time for both engines on this layout, against about 25% for ZeroDuck and
27–28% for DuckDB on 49 files. An absent key alone made DuckDB slightly
slower on the large layout. This workload rewards avoiding a large number
of tiny files. It cannot predict an R2 speedup.

Part 15 took **1.24 / 1.31 ms** through indexed ZeroDuck, including local
Parquet access, versus 5.54 / 5.29 ms without the index. The [emulated
read trace](window-reads.json) splits the index work into four directory
pages of 32,832 bytes each, one leaf of 8,256 bytes, one 8,224-byte map,
a 32-byte list header and 38 IDs of eight bytes each. These are application
reads, separate from OS cache hits, network transactions and data pages.
A remote layout would have to address round trips as well as byte volume.

**A check that caught a real mistake.** Initially the new lookup returned
the correct answer by scanning all files. A second 64-file guard after
SQL parsing bypassed the optimization. Replacing a proven noncandidate
path with a missing file exposed the scan. Both guards now agree. The
[native regression](../../tpch/window-check.sh) and [layout check](../../tpch/layout.py)
protect the path, including a full scan beyond 1,024 files.

## Index creation and changes

- Both native extractors agreed with independent decoding on each real
  and modified file. The second fixture has 524,288 rows with 22,820
  NULL keys and mixed dictionary/plain encodings. The two directories
  returned every expected mask for **371,228 keys** across those fixtures.
  The 1,024-file reader separately checked **200,000 complete ID lists**
  and one miss. These lists address a sparse domain of 133,027,248
  possible ordinals. Only the 1,024 supplied paths contain data.
- Extracting SF1 keys from decoded writer input took 216 / 203 ms.
  Reading the keys back from 49 Parquet files took 1.89 / 2.78 seconds
  with one backfill process per file. These paths have different starting
  inputs and startup costs. The decoded-input result excludes producing
  the Parquet itself.
- Per repetition, 24 copies of those same decoded vectors passed through
  extraction and byte comparison. The median over three repetitions was
  **5.28 / 4.63 s** for 144,029,160 rows or **1.152 GB of key payload**.
  That is 27.28 / 31.10 million rows per second. No unique gigabyte
  refresh, remote read, distributed merge, upload or commit was timed.
  Python built the verified test packages offline. A durable production
  index build remains unmeasured. [A](build.csv) · [B](repeat/build.csv)
- The [version test](bounds.json) replaced one of eight files per step,
  always adding a qualifying row. It maintained 57 versioned local packs
  and audited 1,683,211 key records. Per run, 225 native SQL checks
  included old readers, fresh readers, lagging indexes, scans and a late
  reread of the first version. An old version token retained all eight
  inputs for the new query. A matching token allowed pruning.
- In the parallel [Lance test](lance.json), using only old matches that
  were still live produced a stale answer in **56 of 56 deliberate
  traps**. We supplied the external live set and included all uncovered
  files. This returned all 56 correct results with **126 of 448** candidate
  file occurrences, 71.9% fewer than scanning all eight each time. This
  is a file count. The test made no remote requests. Another 56 checks
  each covered older versions, appended data and later maintenance.
  Lance reported 183,869 rows outside its B-tree before index maintenance
  and zero afterward. Unindexed rows already present in Lance remain
  queryable. A Parquet file absent from Lance needs the external coverage rule.

## What could still fail at scale

The [directory test](pages.json) kept 1,024 real leaves from an address
space of 7,981,634,823 leaves at the deepest setting. Its 76,744,704-byte
sample carried logical addresses up to 59,513,068,624,704. A separate sparse
file exercised a real seek above 4 GiB. Across four depths, 14,356 probes
checked hits, misses, offsets and page counts. An unmaterialized branch
was rejected. The [list reader](postings.json) separately returned
226,155 expected IDs in 4,101 lookups, including one 131,072-entry list
and an additional case using IDs above 2³². The large synthetic index is
separate from the complete SQL sample. Its total size is a planning model.

The [instruction checks](wide-proof.json) proved 14 local contracts with
two solvers, including signed key digits and buffer bounds. A broken
high-word rule was refuted. [Emulation](../../../verification/index_window.py)
also tested short reads at every step, malformed maps and exact selected
slots. These results do not prove the full parser, absence of missing keys
in an arbitrary input, consistency of publication or Iceberg delete handling.
**A matching token is insufficient.** In a separate negative control,
substituting an intentionally incomplete list with the same version token
made the raw hook return `0,NULL` for part 15. The correct answer was
`41,1020236.15`. The [staging check](../../tpch/admit.sh) verifies the
ordered file identities and pack contents against the recorded fixtures
before timing. It rejected the substituted file and accepted a clean
regeneration. Verification at staging assumes immutability afterward.
A remote system must bind coverage and verified object versions without
rehashing the whole lake on each query. See the [correctness plan](../../../INDEX-VALIDATION.md).
