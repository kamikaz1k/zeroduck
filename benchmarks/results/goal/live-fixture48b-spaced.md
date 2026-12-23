# channel-next and DuckDB 2.0.1 with both processes kept open

Synthetic protocol check only. Exclude this test from performance results.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 1.947× | 1.937× | 34.50 | 66.82 | +1.09 | 1.977× | 10/24 | 1.1% |
| a | 12 | 1.952× | 1.926× | 34.02 | 65.53 | +1.25 | 1.891× | 5/12 | 5.4% |
| b | 12 | 1.966× | 1.920× | 34.91 | 67.03 | +1.39 | 1.984× | 5/12 | 0.8% |
| channel-next first | 12 | 2.010× | 1.955× | 33.63 | 65.73 | +0.76 | 2.002× | 6/12 | 0.0% |
| duck first | 12 | 1.866× | 1.833× | 37.09 | 67.96 | +3.11 | 1.769× | 4/12 | 11.6% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 2.61 | 5.27 | 2.035× | -0.03 | 14/24 |
| Users by agent | 2.75 | 5.02 | 1.773× | +0.24 | 9/24 |
| Users by language | 2.95 | 4.92 | 1.707× | +0.49 | 3/24 |
| Users by campaign source | 3.05 | 4.89 | 1.581× | +0.61 | 4/24 |
| Top titles by users | 2.92 | 5.10 | 1.727× | +0.38 | 6/24 |
| Country and OS | 2.46 | 4.93 | 2.007× | -0.01 | 13/24 |
| Minor version and OS | 2.46 | 4.79 | 1.865× | +0.06 | 10/24 |
| Original URL and search engine | 2.56 | 5.24 | 2.005× | -0.06 | 13/24 |
| Distinct original URLs | 2.16 | 4.50 | 2.129× | -0.09 | 17/24 |
| Distinct titles | 2.22 | 4.43 | 2.054× | +0.00 | 13/24 |
| Distinct campaigns | 2.19 | 4.39 | 2.129× | -0.00 | 16/24 |
| Distinct client addresses | 2.43 | 4.43 | 1.755× | +0.22 | 8/24 |
| Referer contains www. | 1.89 | 4.39 | 2.336× | -0.31 | 18/24 |
| Original URL starts with https:// | 1.85 | 4.53 | 2.335× | -0.41 | 19/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-next | 0.38 | 0.00 | 43.77 | 0.18 | 0.08 | 65.53 | 45.09 | 0.00 |
| a | duck | 0.25 | 23.66 | 65.27 | 8.42 | 111.95 | 165.70 | 43.65 | 0.00 |
| b | channel-next | 0.36 | 0.00 | 40.55 | 0.15 | 0.09 | 59.30 | 39.24 | 0.00 |
| b | duck | 0.22 | 23.52 | 68.09 | 9.42 | 105.50 | 163.34 | 47.98 | 0.00 |

[Forward](live-fixture48b-spaced-a.csv) · [Reverse](live-fixture48b-spaced-b.csv) · [Protocol](live-fixture48b-spaced-sample-open.txt) · [Verification](live-fixture48b-spaced-evidence.sha256) · [Driver](../../vm/connected.sh)

