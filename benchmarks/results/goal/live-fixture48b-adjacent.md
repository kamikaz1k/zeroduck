# channel-next and DuckDB 2.0.1 with both processes kept open

Synthetic protocol check only. Exclude this test from performance results.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.011× | 1.997× | 35.17 | 70.24 | +0.05 | 1.930× | 9/24 | 3.5% |
| a | 12 | 2.052× | 2.011× | 38.65 | 77.73 | -0.21 | 1.948× | 5/12 | 2.6% |
| b | 12 | 1.992× | 1.916× | 32.26 | 61.82 | +1.35 | 1.930× | 4/12 | 3.5% |
| channel-next first | 12 | 1.964× | 1.950× | 35.65 | 69.52 | +0.89 | 1.918× | 4/12 | 4.1% |
| duck first | 12 | 2.043× | 2.042× | 35.26 | 72.01 | -0.74 | 1.961× | 5/12 | 2.0% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 2.77 | 5.37 | 1.882× | +0.08 | 6/24 |
| Users by agent | 2.88 | 4.85 | 1.836× | +0.46 | 10/24 |
| Users by language | 3.10 | 5.31 | 1.749× | +0.45 | 6/24 |
| Users by campaign source | 3.02 | 5.31 | 1.733× | +0.37 | 5/24 |
| Top titles by users | 2.96 | 5.41 | 1.802× | +0.26 | 9/24 |
| Country and OS | 2.38 | 5.07 | 2.338× | -0.16 | 20/24 |
| Minor version and OS | 2.41 | 5.25 | 2.068× | -0.21 | 14/24 |
| Original URL and search engine | 2.50 | 5.29 | 1.973× | -0.15 | 11/24 |
| Distinct original URLs | 2.15 | 5.00 | 2.296× | -0.35 | 18/24 |
| Distinct titles | 2.27 | 4.55 | 2.107× | -0.01 | 15/24 |
| Distinct campaigns | 2.08 | 4.83 | 2.246× | -0.33 | 18/24 |
| Distinct client addresses | 2.67 | 4.96 | 1.689× | +0.19 | 9/24 |
| Referer contains www. | 2.04 | 4.38 | 2.145× | -0.15 | 15/24 |
| Original URL starts with https:// | 1.93 | 4.66 | 2.491× | -0.40 | 17/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-next | 0.48 | 0.00 | 42.45 | 0.19 | 0.09 | 72.60 | 49.88 | 0.00 |
| a | duck | 0.28 | 26.47 | 707.43 | 11.10 | 106.62 | 201.59 | 69.13 | 0.00 |
| b | channel-next | 0.67 | 0.00 | 35.67 | 0.14 | 0.08 | 56.20 | 36.85 | 0.00 |
| b | duck | 0.24 | 24.70 | 76.22 | 8.92 | 104.48 | 152.47 | 52.78 | 0.00 |

[Forward](live-fixture48b-adjacent-a.csv) · [Reverse](live-fixture48b-adjacent-b.csv) · [Protocol](live-fixture48b-adjacent-sample-open.txt) · [Verification](live-fixture48b-adjacent-evidence.sha256) · [Driver](../../vm/connected.sh)

