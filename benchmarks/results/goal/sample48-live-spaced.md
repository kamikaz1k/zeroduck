# channel-idle and DuckDB 2.0.1 with both processes kept open

File set **spaced** with 8,000,000 rows in ClickBench shards 5, 16, 27, 38, 49, 60, 71, 82. The [session executable](sample48-open-selection.json) and [CLI](sample48-selection.json) were recorded before these file-list trials. See the [CLI comparison](sample48.md). File digests, row counts, all answers and cutoff sizes match that comparison. These files overlap the full dataset. Each result at a tied limit must contain every winner above the cutoff, ten distinct eligible rows and no other row before normalization.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 1.824× | 1.859× | 477.82 | 888.25 | +33.70 | 1.890× | 7/24 | 5.5% |
| a | 12 | 1.820× | 1.942× | 486.40 | 944.71 | +14.04 | 1.929× | 4/12 | 3.6% |
| b | 12 | 1.819× | 1.939× | 457.84 | 887.79 | +13.95 | 1.831× | 3/12 | 8.4% |
| channel-idle first | 12 | 1.826× | 1.957× | 478.82 | 937.20 | +10.22 | 1.980× | 4/12 | 1.0% |
| duck first | 12 | 1.805× | 1.806× | 475.56 | 858.81 | +46.16 | 1.831× | 3/12 | 8.4% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 18.31 | 37.81 | 2.079× | -0.59 | 14/24 |
| Users by agent | 18.76 | 37.20 | 1.979× | +0.16 | 11/24 |
| Users by language | 21.93 | 43.73 | 2.003× | +0.06 | 12/24 |
| Users by campaign source | 10.82 | 16.33 | 1.459× | +2.66 | 4/24 |
| Top titles by users | 166.82 | 337.62 | 2.138× | -1.99 | 14/24 |
| Country and OS | 20.95 | 25.33 | 1.208× | +8.28 | 0/24 |
| Minor version and OS | 24.89 | 25.63 | 1.090× | +12.07 | 0/24 |
| Original URL and search engine | 29.85 | 24.05 | 0.812× | +17.82 | 0/24 |
| Distinct original URLs | 15.46 | 21.81 | 1.382× | +4.56 | 1/24 |
| Distinct titles | 100.97 | 165.29 | 1.575× | +18.33 | 4/24 |
| Distinct campaigns | 1.83 | 8.01 | 4.342× | -2.18 | 23/24 |
| Distinct client addresses | 9.49 | 28.34 | 3.075× | -4.68 | 21/24 |
| Referer contains www. | 29.88 | 104.87 | 3.569× | -22.56 | 23/24 |
| Original URL starts with https:// | 7.86 | 12.24 | 1.582× | +1.74 | 4/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-idle | 0.31 | 0.00 | 536.78 | 9.93 | 159.16 | 3067.36 | 542.75 | 0.00 |
| a | duck | 0.25 | 28.01 | 1738.74 | 46.72 | 1290.79 | 6168.54 | 804.28 | 0.00 |
| b | channel-idle | 0.49 | 0.00 | 509.35 | 6.31 | 159.13 | 2621.14 | 437.82 | 0.00 |
| b | duck | 0.28 | 26.61 | 856.13 | 48.35 | 1274.80 | 5626.15 | 674.65 | 0.00 |

[Forward](sample48-live-spaced-a.csv) · [Reverse](sample48-live-spaced-b.csv) · [Protocol](sample48-live-spaced-sample-open.txt) · [Verification](sample48-live-spaced-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sample48-live-spaced-a-load](sample48-live-spaced-a-load.csv) | 567 | 453 | 1,960 | 8 | 41,826 | 41,427 | [Before](sample48-live-spaced-a-load-start.txt) · [After](sample48-live-spaced-a-load-end.txt) |
| [sample48-live-spaced-b-load](sample48-live-spaced-b-load.csv) | 131 | 0 | 998 | 6 | 23,896 | 22,559 | [Before](sample48-live-spaced-b-load-start.txt) · [After](sample48-live-spaced-b-load-end.txt) |
