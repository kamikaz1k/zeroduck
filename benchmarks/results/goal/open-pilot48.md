# channel-fresh and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 5 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 8 | 1.751× | 1.319× | 372.06 | 490.93 | +126.59 | 1.245× | 1/8 | 37.8% |
| a | 4 | 1.849× | 1.407× | 343.70 | 483.43 | +101.99 | 1.387× | 1/4 | 30.6% |
| b | 4 | 1.508× | 1.177× | 435.47 | 512.37 | +179.28 | 1.168× | 0/4 | 41.6% |
| channel-fresh first | 4 | 1.807× | 1.551× | 424.44 | 658.21 | +95.34 | 1.442× | 1/4 | 27.9% |
| duck first | 4 | 1.648× | 1.152× | 385.63 | 444.14 | +163.56 | 1.168× | 0/4 | 41.6% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Distinct original URLs | 102.67 | 117.13 | 1.123× | +44.10 | 1/8 |
| Original URL and search engine | 117.13 | 147.79 | 1.186× | +43.23 | 1/8 |
| Original URL starts with https:// | 6.90 | 28.16 | 4.328× | -7.18 | 6/8 |
| Users by language | 23.11 | 49.04 | 2.111× | -1.41 | 5/8 |
| Distinct titles | 122.25 | 148.80 | 1.352× | +47.85 | 1/8 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-fresh | 2.98 | 0.00 | 935.78 | 0.21 | 0.06 | 2180.78 | 495.32 | 0.00 |
| a | duck | 0.92 | 100.86 | 486.24 | 41.04 | 952.64 | 3794.53 | 763.74 | 0.00 |
| b | channel-fresh | 0.49 | 0.00 | 513.71 | 0.24 | 0.06 | 2761.55 | 790.22 | 0.00 |
| b | duck | 1.43 | 42.19 | 960.25 | 50.06 | 876.66 | 3411.61 | 635.97 | 0.00 |

[Forward](open-pilot48-a.csv) · [Reverse](open-pilot48-b.csv) · [Protocol](open-pilot48-connected.txt) · [Verification](open-pilot48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [open-pilot48-a-load](open-pilot48-a-load.csv) | 121 | 449 | 299 | 1 | 7,980 | 8,913 | [Before](open-pilot48-a-load-start.txt) · [After](open-pilot48-a-load-end.txt) |
| [open-pilot48-b-load](open-pilot48-b-load.csv) | 298 | 494 | 380 | 2 | 17,452 | 18,735 | [Before](open-pilot48-b-load-start.txt) · [After](open-pilot48-b-load-end.txt) |
