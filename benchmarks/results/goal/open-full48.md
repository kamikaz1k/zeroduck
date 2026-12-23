# channel-fresh and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 18 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.356× | 2.031× | 4374.62 | 8884.56 | -67.66 | 2.142× | 13/24 | 0.0% |
| a | 12 | 2.383× | 1.717× | 4616.35 | 7928.48 | +652.11 | 1.641× | 5/12 | 18.0% |
| b | 12 | 2.380× | 2.180× | 4466.54 | 9736.80 | -401.86 | 2.266× | 8/12 | 0.0% |
| channel-fresh first | 12 | 2.349× | 2.148× | 4058.86 | 8717.64 | -299.96 | 2.404× | 7/12 | 0.0% |
| duck first | 12 | 2.427× | 1.850× | 4827.85 | 8931.71 | +361.99 | 2.031× | 6/12 | 0.0% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| NYC taxi | 60.25 | 95.90 | 1.741× | +12.30 | 10/24 |
| Hits regions | 11.17 | 19.15 | 1.638× | +1.59 | 10/24 |
| SF10 lineitem | 241.28 | 304.26 | 1.263× | +89.16 | 8/24 |
| Q2 count | 7.60 | 54.12 | 7.323× | -19.47 | 21/24 |
| Q8 grouped count | 4.62 | 51.99 | 10.707× | -21.37 | 22/24 |
| URL nonempty | 91.47 | 115.45 | 1.812× | +33.74 | 11/24 |
| Title nonempty | 140.84 | 166.52 | 1.489× | +57.58 | 6/24 |
| Model nonempty | 1.77 | 7.38 | 3.689× | -1.92 | 22/24 |
| Q37 URL ranking | 50.78 | 77.55 | 1.902× | +12.01 | 10/24 |
| Q38 Title ranking | 18.64 | 45.69 | 2.565× | -4.20 | 18/24 |
| Q5 distinct users | 197.66 | 434.41 | 2.256× | -19.55 | 15/24 |
| Q6 distinct phrases | 435.93 | 539.49 | 1.402× | +166.19 | 6/24 |
| Q13 phrase ranking | 358.93 | 746.19 | 2.280× | -14.16 | 14/24 |
| Q21 URL contains | 1197.79 | 2522.67 | 2.018× | -63.54 | 12/24 |
| Q9 distinct users by region | 338.64 | 638.95 | 1.816× | +19.17 | 11/24 |
| Q11 distinct users by model | 81.72 | 212.19 | 2.568× | -24.37 | 15/24 |
| Q14 distinct users by phrase | 596.74 | 1559.79 | 2.427× | -183.15 | 17/24 |
| Q15 engine and phrase ranking | 538.79 | 1292.87 | 2.211× | -107.65 | 13/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-fresh | 0.51 | 0.00 | 4074.83 | 0.33 | 0.06 | 30946.82 | 8456.31 | 2525.20 |
| a | duck | 0.38 | 40.43 | 15053.58 | 116.85 | 1971.73 | 68468.73 | 16216.51 | 3481.89 |
| b | channel-fresh | 1.94 | 0.00 | 4832.45 | 0.38 | 0.06 | 34736.51 | 8344.63 | 1228.76 |
| b | duck | 1.14 | 135.75 | 8028.69 | 218.67 | 1908.16 | 90900.24 | 27410.99 | 3170.43 |

[Forward](open-full48-a.csv) · [Reverse](open-full48-b.csv) · [Protocol](open-full48-connected.txt) · [Verification](open-full48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [open-full48-a-load](open-full48-a-load.csv) | 2,842 | 2,590 | 37,781 | 34 | 281,205 | 279,014 | [Before](open-full48-a-load-start.txt) · [After](open-full48-a-load-end.txt) |
| [open-full48-b-load](open-full48-b-load.csv) | 3,221 | 2,853 | 28,032 | 43 | 363,828 | 359,302 | [Before](open-full48-b-load-start.txt) · [After](open-full48-b-load-end.txt) |
