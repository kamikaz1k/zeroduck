# channel-idle and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.084× | 1.990× | 575.54 | 1145.42 | +2.83 | 2.162× | 14/24 | 0.0% |
| a | 12 | 2.083× | 1.905× | 626.18 | 1192.89 | +29.74 | 2.162× | 7/12 | 0.0% |
| b | 12 | 2.073× | 2.153× | 532.17 | 1146.00 | -40.83 | 2.177× | 7/12 | 0.0% |
| channel-idle first | 12 | 2.228× | 2.168× | 547.69 | 1187.42 | -46.02 | 2.349× | 8/12 | 0.0% |
| duck first | 12 | 1.965× | 1.873× | 591.50 | 1108.12 | +37.44 | 1.953× | 6/12 | 2.3% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 21.36 | 43.85 | 2.182× | -0.57 | 13/24 |
| Users by agent | 21.29 | 40.19 | 1.946× | +1.20 | 11/24 |
| Users by language | 25.21 | 50.85 | 1.941× | -0.21 | 11/24 |
| Users by campaign source | 10.97 | 14.48 | 1.402× | +3.73 | 2/24 |
| Top titles by users | 152.48 | 361.33 | 2.384× | -28.19 | 21/24 |
| Country and OS | 23.91 | 27.43 | 1.152× | +10.19 | 3/24 |
| Minor version and OS | 26.61 | 29.10 | 1.133× | +12.06 | 2/24 |
| Original URL and search engine | 92.23 | 128.88 | 1.450× | +27.79 | 4/24 |
| Distinct original URLs | 61.01 | 112.12 | 1.852× | +4.95 | 10/24 |
| Distinct titles | 88.11 | 156.00 | 1.868× | +10.11 | 9/24 |
| Distinct campaigns | 2.01 | 7.57 | 3.881× | -1.77 | 20/24 |
| Distinct client addresses | 11.60 | 36.28 | 2.957× | -6.54 | 22/24 |
| Referer contains www. | 32.51 | 108.41 | 3.192× | -21.69 | 22/24 |
| Original URL starts with https:// | 6.24 | 28.94 | 4.424× | -8.23 | 23/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-idle | 0.64 | 0.00 | 1562.77 | 8.18 | 341.29 | 4451.49 | 836.82 | 0.00 |
| a | duck | 0.32 | 45.64 | 2549.17 | 42.34 | 1300.88 | 8250.73 | 1397.70 | 0.00 |
| b | channel-idle | 0.38 | 0.00 | 823.41 | 11.75 | 341.32 | 3401.77 | 526.99 | 0.00 |
| b | duck | 0.18 | 29.95 | 1160.56 | 45.83 | 1221.56 | 8362.88 | 1061.09 | 0.00 |

[Forward](warm-other48-a.csv) · [Reverse](warm-other48-b.csv) · [Protocol](warm-other48-connected.txt) · [Verification](warm-other48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [warm-other48-a-load](warm-other48-a-load.csv) | 550 | 663 | 1,224 | 7 | 50,601 | 52,413 | [Before](warm-other48-a-load-start.txt) · [After](warm-other48-a-load-end.txt) |
| [warm-other48-b-load](warm-other48-b-load.csv) | 132 | 0 | 1,057 | 6 | 26,168 | 26,009 | [Before](warm-other48-b-load-start.txt) · [After](warm-other48-b-load-end.txt) |
