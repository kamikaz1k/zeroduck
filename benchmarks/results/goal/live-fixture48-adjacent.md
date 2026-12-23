# channel-next and DuckDB 2.0.1 with both processes kept open

Synthetic protocol check only. Exclude this test from performance results.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.196× | 2.199× | 36.42 | 80.06 | -3.62 | 2.106× | 15/24 | 0.0% |
| a | 12 | 1.989× | 2.016× | 40.39 | 81.42 | -0.32 | 1.915× | 4/12 | 4.3% |
| b | 12 | 2.348× | 2.303× | 34.71 | 79.94 | -5.26 | 2.207× | 11/12 | 0.0% |
| channel-next first | 12 | 2.260× | 2.178× | 37.48 | 81.62 | -3.33 | 2.008× | 7/12 | 0.0% |
| duck first | 12 | 2.157× | 2.248× | 35.47 | 79.74 | -4.40 | 2.128× | 8/12 | 0.0% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 2.87 | 6.17 | 2.238× | -0.22 | 17/24 |
| Users by agent | 2.74 | 6.05 | 2.031× | -0.29 | 13/24 |
| Users by language | 2.94 | 6.05 | 1.981× | -0.08 | 11/24 |
| Users by campaign source | 3.25 | 6.36 | 1.983× | +0.07 | 10/24 |
| Top titles by users | 3.18 | 6.37 | 1.948× | -0.01 | 11/24 |
| Country and OS | 2.40 | 5.88 | 2.399× | -0.55 | 20/24 |
| Minor version and OS | 2.44 | 5.84 | 2.467× | -0.49 | 15/24 |
| Original URL and search engine | 2.78 | 5.96 | 2.122× | -0.20 | 16/24 |
| Distinct original URLs | 2.11 | 5.30 | 2.312× | -0.54 | 16/24 |
| Distinct titles | 2.27 | 5.12 | 2.245× | -0.29 | 15/24 |
| Distinct campaigns | 2.20 | 5.33 | 2.430× | -0.46 | 17/24 |
| Distinct client addresses | 3.17 | 5.15 | 1.859× | +0.60 | 9/24 |
| Referer contains www. | 2.07 | 5.15 | 2.307× | -0.50 | 17/24 |
| Original URL starts with https:// | 1.99 | 5.33 | 2.572× | -0.68 | 20/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-next | 0.36 | 0.00 | 38.53 | 0.17 | 0.08 | 74.09 | 45.62 | 0.00 |
| a | duck | 0.29 | 26.63 | 75.16 | 28.64 | 103.01 | 207.73 | 69.36 | 0.00 |
| b | channel-next | 0.49 | 0.00 | 36.48 | 0.17 | 0.09 | 62.88 | 43.23 | 0.00 |
| b | duck | 0.33 | 26.86 | 85.18 | 8.50 | 105.26 | 200.75 | 64.05 | 0.00 |

[Forward](live-fixture48-adjacent-a.csv) · [Reverse](live-fixture48-adjacent-b.csv) · [Protocol](live-fixture48-adjacent-sample-open.txt) · [Verification](live-fixture48-adjacent-evidence.sha256) · [Driver](../../vm/connected.sh)

