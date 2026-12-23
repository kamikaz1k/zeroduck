# channel-fresh and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 1.968× | 1.699× | 595.73 | 1011.98 | +89.74 | 1.637× | 6/24 | 18.2% |
| a | 12 | 2.032× | 1.748× | 555.00 | 970.38 | +69.81 | 1.807× | 3/12 | 9.6% |
| b | 12 | 1.901× | 1.581× | 705.92 | 1115.73 | +148.05 | 1.595× | 3/12 | 20.3% |
| channel-fresh first | 12 | 2.057× | 1.836× | 558.83 | 1026.09 | +45.78 | 1.913× | 4/12 | 4.4% |
| duck first | 12 | 1.874× | 1.548× | 661.56 | 1023.90 | +149.61 | 1.557× | 2/12 | 22.2% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 19.38 | 42.05 | 2.210× | -1.64 | 15/24 |
| Users by agent | 18.49 | 39.85 | 2.075× | -1.43 | 18/24 |
| Users by language | 20.72 | 46.44 | 2.351× | -2.50 | 18/24 |
| Users by campaign source | 8.46 | 13.37 | 1.656× | +1.78 | 4/24 |
| Top titles by users | 137.47 | 280.29 | 2.064× | -2.67 | 15/24 |
| Country and OS | 20.04 | 24.09 | 1.176× | +7.99 | 2/24 |
| Minor version and OS | 26.80 | 23.45 | 0.884× | +15.07 | 2/24 |
| Original URL and search engine | 115.14 | 110.37 | 1.041× | +59.95 | 0/24 |
| Distinct original URLs | 78.54 | 103.29 | 1.299× | +26.89 | 0/24 |
| Distinct titles | 95.26 | 150.51 | 1.659× | +20.00 | 5/24 |
| Distinct campaigns | 2.06 | 7.99 | 4.056× | -1.93 | 23/24 |
| Distinct client addresses | 11.39 | 33.09 | 2.788× | -5.16 | 23/24 |
| Referer contains www. | 35.34 | 107.81 | 2.945× | -18.56 | 19/24 |
| Original URL starts with https:// | 6.64 | 29.38 | 4.568× | -8.05 | 23/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-fresh | 1.93 | 0.00 | 1165.96 | 0.17 | 0.06 | 3713.89 | 884.77 | 0.00 |
| a | duck | 2.09 | 44.89 | 1205.25 | 40.83 | 1230.27 | 7018.33 | 805.50 | 0.00 |
| b | channel-fresh | 0.46 | 0.00 | 697.02 | 0.18 | 0.06 | 4113.46 | 1133.17 | 0.00 |
| b | duck | 0.30 | 25.45 | 1004.25 | 43.19 | 1197.96 | 7505.62 | 980.92 | 0.00 |

[Forward](open-other48-a.csv) · [Reverse](open-other48-b.csv) · [Protocol](open-other48-connected.txt) · [Verification](open-other48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [open-other48-a-load](open-other48-a-load.csv) | 107 | 0 | 694 | 6 | 12,345 | 14,993 | [Before](open-other48-a-load-start.txt) · [After](open-other48-a-load-end.txt) |
| [open-other48-b-load](open-other48-b-load.csv) | 347 | 86 | 861 | 5 | 25,695 | 22,765 | [Before](open-other48-b-load-start.txt) · [After](open-other48-b-load-end.txt) |
