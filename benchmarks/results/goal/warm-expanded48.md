# channel-idle and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 18 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.428× | 1.947× | 5037.57 | 9805.98 | +134.58 | 1.994× | 12/24 | 0.3% |
| a | 12 | 2.131× | 1.917× | 5245.59 | 10055.44 | +217.87 | 1.739× | 5/12 | 13.1% |
| b | 12 | 2.707× | 2.049× | 5026.50 | 10297.07 | -122.03 | 2.137× | 7/12 | 0.0% |
| channel-idle first | 12 | 2.744× | 2.295× | 4731.90 | 10861.51 | -698.85 | 2.263× | 7/12 | 0.0% |
| duck first | 12 | 2.223× | 1.720× | 5218.06 | 8976.64 | +729.74 | 1.943× | 5/12 | 2.9% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| NYC taxi | 60.27 | 92.53 | 1.669× | +14.01 | 10/24 |
| Hits regions | 10.66 | 18.80 | 1.727× | +1.26 | 11/24 |
| SF10 lineitem | 225.90 | 289.68 | 1.336× | +81.06 | 7/24 |
| Q2 count | 6.72 | 54.81 | 8.569× | -20.68 | 22/24 |
| Q8 grouped count | 4.95 | 61.99 | 12.203× | -26.05 | 24/24 |
| URL nonempty | 106.53 | 251.57 | 2.066× | -19.26 | 13/24 |
| Title nonempty | 168.06 | 235.35 | 1.725× | +50.38 | 9/24 |
| Model nonempty | 1.82 | 8.63 | 5.148× | -2.50 | 24/24 |
| Q37 URL ranking | 45.46 | 102.65 | 2.194× | -5.86 | 14/24 |
| Q38 Title ranking | 20.30 | 47.69 | 2.474× | -3.54 | 16/24 |
| Q5 distinct users | 281.23 | 465.82 | 2.089× | +48.32 | 12/24 |
| Q6 distinct phrases | 376.84 | 651.80 | 1.640× | +50.94 | 10/24 |
| Q13 phrase ranking | 392.52 | 706.44 | 2.052× | +39.30 | 13/24 |
| Q21 URL contains | 1545.48 | 3071.54 | 1.896× | +9.71 | 11/24 |
| Q9 distinct users by region | 477.25 | 681.19 | 1.611× | +136.65 | 8/24 |
| Q11 distinct users by model | 82.21 | 195.40 | 2.167× | -15.49 | 14/24 |
| Q14 distinct users by phrase | 720.56 | 1727.81 | 2.433× | -143.35 | 15/24 |
| Q15 engine and phrase ranking | 510.82 | 1142.28 | 1.897× | -60.32 | 11/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-idle | 0.79 | 0.00 | 9338.19 | 87.19 | 510.61 | 35681.83 | 6493.66 | 2510.29 |
| a | duck | 0.52 | 65.68 | 12532.60 | 341.14 | 2145.11 | 80188.85 | 21707.03 | 3350.23 |
| b | channel-idle | 0.43 | 0.00 | 6378.08 | 22.69 | 510.56 | 31981.07 | 7418.57 | 1953.98 |
| b | duck | 0.39 | 55.03 | 14483.94 | 309.49 | 1898.88 | 88640.24 | 29431.71 | 3665.04 |

[Forward](warm-expanded48-a.csv) · [Reverse](warm-expanded48-b.csv) · [Protocol](warm-expanded48-connected.txt) · [Verification](warm-expanded48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [warm-expanded48-a-load](warm-expanded48-a-load.csv) | 3,322 | 3,301 | 28,578 | 46 | 402,892 | 397,778 | [Before](warm-expanded48-a-load-start.txt) · [After](warm-expanded48-a-load-end.txt) |
| [warm-expanded48-b-load](warm-expanded48-b-load.csv) | 3,418 | 3,343 | 45,479 | 51 | 433,194 | 430,427 | [Before](warm-expanded48-b-load-start.txt) · [After](warm-expanded48-b-load-end.txt) |
