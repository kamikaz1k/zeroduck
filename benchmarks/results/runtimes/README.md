# Apple Container versus Docker Desktop for Parquet reads

**Use a persistent Apple guest with Linux-local files for repeated
performance work on this Mac. Keep Docker for the one-shot CLI and for
historical comparisons.** The decision concerns the benchmark environment.
The reader and default CLI are unchanged.

[All timings, scaling, throughput and memory](tables.md) · [Method and reproduction](METHOD.md) · [Driver](../../runtimes.sh) · [Plan](../../../PLAN.md)

## How much did switching help?

The eight parallel cases cover three string counts, a taxi aggregate, two
high-cardinality string rankings and projected ClickBench Q37 and Q38.
Each speedup is the geometric mean of ratios of warm median times for the
same query on the same data. Values above one favor Apple.

| Storage | ZeroLang speedup | DuckDB speedup | Cases faster on Apple, ZeroLang / DuckDB |
|---|---:|---:|---:|
| Host-mounted | 1.19× | 1.45× | 7 of 8 / 8 of 8 |
| Linux-local | 1.17× | 1.48× | 7 of 8 / 8 of 8 |

Both passes favored Apple overall, including the pass in reverse order.
Small differences in individual cases can fall within normal timing
variation. Other workloads shared Docker's VM and the Mac. This comparison
does not isolate the hypervisor or establish performance on bare-metal Linux.

**The benchmark environment changed which engine won.** On Linux-local
Docker, ZeroLang had a 1.12× geometric mean advantage over DuckDB.
On Linux-local Apple, DuckDB had a 1.13× advantage over ZeroLang.
The URL Snappy count went from 33.99 vs 52.40 ms on Docker to 29.86 vs
25.70 ms on Apple. DuckDB gained more. Keep both environments labeled
in future reports and repeat close calls. The 2× goal remains open.

## Where storage and scheduling mattered

- Moving from the host mount to ext4 improved ZeroLang by 1.72× on Docker
  and 1.69× on Apple across the parallel cases. The uncompressed URL
  count on Apple fell from 127.04 to 11.99 ms. The projected Q37 gain was
  smaller, from 103.84 to 101.31 ms. Staging is worthwhile for repeated
  scans. A one-off read must also pay for the copy.
- On Apple, scaling the Snappy URL count from one to eight workers gave
  3.57× on host files and 6.74× on local files. The local eight-worker
  run processed 134 million rows per second vs DuckDB's 156 million.
- On the original 100 shards through host mounts, Q37 took 102.09 ms on
  Apple vs 117.10 ms on Docker. DuckDB took 75.44 vs 104.32 ms.
  Q38 took 57.75 vs 70.63 ms, with DuckDB at 51.70 vs 67.64 ms.
  All four configurations ran the six-column projection of every row.
  The original 14.45 GiB layout was only run on the two host mounts.
- On local files the median relative deviation across cases fell from
  8.9% to 6.3% for ZeroLang and rose from 3.5% to 8.7% for DuckDB.
  Apple gave a faster DuckDB baseline with more timing variability here.
- The sampled peak process memory for URL grouping was about 295 MiB for
  ZeroLang and 500 MiB for DuckDB on Apple local, close to Docker's 290
  and 515 MiB. The fastest counts are hard to sample. Only two sweeps
  were possible for each local uncompressed URL count in ZeroLang.
  These are lower bounds and exclude memory used by each VM.

## Why keep Docker for individual commands?

The current Mac wrapper launches a new container per invocation. In the
[separate fresh-container test](startup.csv), the Snappy URL count took
339 ms under Docker and 1,291 ms under Apple for ZeroLang. DuckDB took
532 ms and 1,369 ms respectively. Services were already up and images
were cached. Reusing a guest amortizes that startup cost.

All 960 timed results including warmups matched, along with 72 final
memory-run results and 20 one-shot counts. The [result validator](../../runtime_report.py)
checks hashes across schedules, configurations and layouts. The
[execution order](order.log) includes the discarded memory-sampler
attempts. The memory sampler now discovers workers by parent ID on both
kernels.
