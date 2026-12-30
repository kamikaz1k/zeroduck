# When the path list or the groups no longer fit

**29 December 2026 · One Linux ARM64 core · Local Parquet · DuckDB 2.0.1**

[Try the reader](../../../README.md#stream-a-file-list) · [How it works](../../../engine/sql/stream/README.md) · [Reproduce](../../stream/README.md) · [Previous limits](../tpch/EXECUTION.md) · [Scale plan](../../../TPCH-PB-PLAN.md#streaming-and-spilling)

**One query crossed both previous limits.** With 8,192 non-NULL keys
in memory, ZeroDuck returned every one of 196,612 counts from 65,537
distinct small files. It kept at most 6.0 MiB of logical scratch.
A separate check capped the process at 16 open descriptors and
permuted the files. The old argument-based reader rejected 65,536
short path arguments or 131,073 integer groups, even with LIMIT 10.

**The larger local TPC-H test checked all the counts.** The 1.5 million
ranked order IDs matched DuckDB byte for byte. Reversing the file list
and cutting the in-memory allowance to 4,096 keys gave the same full
answer. The top-ten timings below include only the ten returned rows.

## Elapsed time

Medians from [168 timed executions](runs.csv) in [32 configurations](summary.csv).
All successful warm-ups and measured executions matched the expected
CSV. A separate failed DuckDB attempt is recorded below. Each timed
process includes startup, SQL parsing and planning, input handling,
aggregation, any disk work and CSV output. The index is off.

| Workload | Repeats each | ZeroDuck | DuckDB | DuckDB setting |
|---|---:|---:|---:|---:|
| 49 SF1 files, four scalar aggregates | 7 | 85.7 ms | 90.6 ms | 64 MiB |
| 1,024 narrow SF1 files, same aggregates | 7 | 92.9 ms | 225.0 ms | 64 MiB |
| 1,000 part IDs after filtering, top ten | 7 | 36.1 ms | 110.0 ms | 64 MiB |
| 200,000 parts, top ten | 7 | 448.9 ms | 223.1 ms | 64 MiB |
| Same top ten with DuckDB spilling | 7 | 448.9 ms¹ | 462.1 ms | 16 MiB |
| All 200,000 counts in rank order | 5 | 407.3 ms | 274.3 ms | 64 MiB |
| 1,024 narrow files, part top ten | 5 | 473.5 ms | 381.1 ms | 64 MiB |
| 1.5 million orders, top ten | 5 | 310.8 ms | 270.7 ms | 128 MiB |
| 171,229 groups, signed extremes and NULLs | 5 | 43.5 ms | 156.2 ms | 64 MiB |
| 65,537 distinct tiny files, four aggregates | 3 | 348.6 ms | 4,990.7 ms | 512 MiB |
| 65,537 distinct tiny files, all counts | 3 | 566.5 ms | 6,267.6 ms | 512 MiB |

¹ Reuses the same ZeroDuck observations. The key allowance was 131,072
except for the two tiny-file rows, which used 8,192. DuckDB's
`memory_limit` and ZeroDuck's key budget constrain different things.
The separate all-count and top-ten runs had overlapping time ranges.
A shorter output still has to complete every group. The observed
407 vs 449 ms does not establish an advantage for returning more rows.

### How much does the file list matter?

In the table above, DuckDB used a direct Parquet glob and ZeroDuck got
a prepared list. Creating that list happened outside timing. We repeated
two tests with **both engines starting from the same counted list**.
DuckDB read it into a list variable with SQL and fed it to
`read_parquet`. ZeroDuck parsed it in 64 KiB blocks. Both paths include
list consumption. Neither test requires remote discovery.

| Matched path list | ZeroDuck | DuckDB | Result |
|---|---:|---:|---|
| 49 files, rank 200,000 parts | 411.0 ms | 204.6 ms | Same ten winners |
| 65,537 files, return all 196,612 groups | 541.8 ms | 7,076.4 ms | Same full ranking |

The winner stayed the same on each workload. These comparisons include
differences in how the engines represent a list, parse footers and execute
SQL. The tiny-file case has only 64 rows per object. It magnifies per-file
costs, and says little about large files or network latency.

### One million occurrences

The list repeated one 64-row Parquet file. At 65,536 occurrences ZeroDuck
took 292 ms and DuckDB took 3.63 s. At **one million occurrences** ZeroDuck
returned **64,000,000** in **4.19 s** (three timed runs, 4.17–4.28 s).
The guest reported median peak RSS of 388 KiB for ZeroDuck at both lengths.
Such small kernel readings are coarse. The stronger evidence for bounded
list storage is the [fixed buffer and reused path slot](../../../engine/MEMORY.md#streaming-sql).

DuckDB's million-path SQL list control returned an allocation failure
and no answer after 48.05 s on one attempt. The CLI had a 512 MiB engine
setting and a 3 GiB process address-space ceiling, with a reported peak
RSS of 2.63 GiB. This is a resource limit of that configuration and way
of supplying paths. No general DuckDB file limit or speed ratio follows
from a failed run. This test exercised repeated path semantics. Only
the 65,537-file experiment used that many separate physical objects.

## What spilling costs

```sql
SELECT l_partkey,count(*) FROM t
GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10;
```

| Live keys | Median | Median peak RSS | Initial runs | Merge passes | Peak scratch | Written | Read |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 131,072 | 449 ms | 8.2 MiB | 29 | 3 | 68.7 MiB | 71.7 MiB | 71.7 MiB |
| 32,768 | 576 ms | 3.8 MiB | 168 | 4 | 132.6 MiB | 144.8 MiB | 144.8 MiB |
| 4,096 | 800 ms | 2.4 MiB | 1,451 | 6 | 175.0 MiB | 238.3 MiB | 238.3 MiB |

The winner was part 49981 with 57 rows. It did not appear in any of
the 49 file-level top tens. Combining only those shortlists would have
[missed all ten winners](../tpch/EXECUTION.md). The current implementation
merges equal keys before ranking. It never rereads the input per run.

- The filtered 1,000-part query opened no scratch files. The full part
  ranking stopped without output at 68 MiB and succeeded at 69 MiB.
  The quota covers both live generations during a merge.
- **Locality mattered more than the final group count here.** The
  1.5 million order groups took 12 initial runs and 45.8 MiB peak scratch.
  Rows for the same order were close together. The 200,000 part IDs
  recurred across batches, producing 29 runs and 68.7 MiB peak scratch.
- DuckDB's 64 MiB profile showed zero spill. At 16 MiB the profile
  reported 42.6 MiB spilled and a 67.5 MiB peak temporary directory.
  Process RSS medians were 64.1 and 62.2 MiB respectively. Those engine
  counters come from the warm-up. ZeroDuck counts logical file lengths
  and application reads and writes on every trial. Neither is a
  measurement of physical device traffic.

## Correctness and limits

- The sample used all 6,001,215 SF1 LINEITEM rows across 49 files
  (205,487,847 bytes) and the same keys and prices across 1,024 narrow
  files (59,998,447 bytes). The four aggregates were
  `6001215,229577310901.20,901.00,104949.50` on both. A separate modified
  64-file sample includes NULLs and signed endpoints. The tiny-file
  generator independently specifies all 4,194,368 rows (50,162,928
  Parquet bytes), the arithmetic-series sum and every group count.
- [Native checks](../../stream/check.sh) passed 361 generated DuckDB
  comparisons (149 scalar, 212 grouped), 92 also calculated independently.
  The suite checked 29 additional answers, 47 clean rejections, live
  scratch cleanup on TERM and KILL, and a successful retry. Every part
  count on both layouts and every count on the modified sample matched
  at three capacities. The 131,071/131,072/131,073 boundary includes a
  separate NULL group.
- The [bundled CLI test](../../../tests/sql/stream.sh) passed in Apple
  Containers and Docker on the Mac. It covers the in-memory and spill
  answers, duplicate paths, refused scratch and a missing final file.
  The timed runs above started the executables inside a persistent guest.
- [231 emulated checks](io.json) exercised, among other things, short
  and interrupted transfers, disk errors, malformed run lengths, count
  overflow and late output failures. [12 local ZeroLang contracts](proofs.json)
  passed with two solvers. A deliberately wrong merge was refuted.
  Coverage does not amount to a proof of the whole reader. Use results
  only after a successful exit.
- A fresh process on a single pinned CPU in a 5 GiB Apple Linux ARM64
  VM read warm local files. Each configuration had one excluded warm-up.
  The harness rotated execution order, applied a 3 GiB address limit
  and allowed 256 MiB of temporary files per engine. Peak RSS excludes
  untouched address reservations and does not capture all filesystem
  caching. See [queries](queries.tsv), [hashes and control profiles](audit.json),
  [harness](../../stream/bench.sh) and [resource timer](../../stream/meter.c).
- The 60,208-byte reader is opt-in. It covers scalar aggregates and
  COUNT(*) grouped by one signed integer. There is no automatic spill
  for joins or DISTINCT. No R2 data, Iceberg discovery, full petabyte
  or complete TPC-H query suite ran through this path.
