# channel-next and DuckDB 2.0.1 with both processes kept open

Synthetic protocol check only. Exclude this test from performance results.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 1.934× | 1.924× | 34.25 | 65.89 | +1.31 | 1.964× | 8/24 | 1.8% |
| a | 12 | 1.922× | 1.927× | 33.75 | 65.03 | +1.24 | 1.966× | 4/12 | 1.7% |
| b | 12 | 1.973× | 1.926× | 34.95 | 67.31 | +1.29 | 1.938× | 4/12 | 3.1% |
| channel-next first | 12 | 1.973× | 1.947× | 34.29 | 66.75 | +0.91 | 1.908× | 4/12 | 4.6% |
| duck first | 12 | 1.918× | 1.880× | 34.55 | 64.94 | +2.08 | 1.966× | 4/12 | 1.7% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 2.65 | 4.96 | 1.913× | +0.17 | 10/24 |
| Users by agent | 2.63 | 4.82 | 1.858× | +0.22 | 7/24 |
| Users by language | 2.89 | 4.88 | 1.741× | +0.45 | 4/24 |
| Users by campaign source | 3.04 | 5.26 | 1.618× | +0.41 | 5/24 |
| Top titles by users | 2.89 | 5.12 | 1.822× | +0.33 | 7/24 |
| Country and OS | 2.43 | 4.97 | 2.064× | -0.05 | 15/24 |
| Minor version and OS | 2.40 | 4.80 | 1.955× | +0.00 | 10/24 |
| Original URL and search engine | 2.60 | 4.92 | 1.905× | +0.14 | 9/24 |
| Distinct original URLs | 2.13 | 4.52 | 2.068× | -0.12 | 16/24 |
| Distinct titles | 2.20 | 4.35 | 2.004× | +0.02 | 12/24 |
| Distinct campaigns | 2.17 | 4.46 | 2.049× | -0.06 | 13/24 |
| Distinct client addresses | 2.31 | 4.38 | 1.958× | +0.12 | 9/24 |
| Referer contains www. | 1.96 | 4.15 | 2.082× | -0.11 | 18/24 |
| Original URL starts with https:// | 1.95 | 4.30 | 2.117× | -0.20 | 16/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-next | 0.31 | 0.00 | 36.53 | 0.13 | 0.08 | 56.79 | 42.37 | 0.00 |
| a | duck | 0.27 | 24.65 | 65.55 | 9.17 | 107.66 | 159.66 | 44.47 | 0.00 |
| b | channel-next | 0.39 | 0.00 | 34.80 | 0.13 | 0.08 | 57.30 | 38.68 | 0.00 |
| b | duck | 0.22 | 24.50 | 60.46 | 10.03 | 107.62 | 171.85 | 60.27 | 0.00 |

[Forward](live-fixture48-spaced-a.csv) · [Reverse](live-fixture48-spaced-b.csv) · [Protocol](live-fixture48-spaced-sample-open.txt) · [Verification](live-fixture48-spaced-evidence.sha256) · [Driver](../../vm/connected.sh)

