### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 234.30 | 442.75 | 206.28 | 1.15× | 2.15× | 20/24 | 24/24 |
| report-Q11-100 | 53.56 | 145.56 | 53.10 | 1.01× | 2.45× | 13/24 | 24/24 |
| report-Q14-100 | 519.71 | 1154.53 | 583.48 | 0.96× | 2.35× | 11/24 | 24/24 |
| report-Q9-8 | 30.61 | 39.30 | 30.80 | 0.98× | 1.30× | 12/24 | 18/24 |
| report-Q11-8 | 10.51 | 14.51 | 9.93 | 1.01× | 1.49× | 14/24 | 23/24 |
| report-Q14-8 | 46.47 | 81.32 | 49.38 | 0.98× | 1.62× | 9/24 | 24/24 |
| pairs-runs | 8.20 | 18.15 | 7.52 | 1.03× | 2.30× | 15/24 | 24/24 |
| pairs-shuffled | 22.46 | 29.61 | 20.25 | 1.10× | 1.46× | 19/24 | 23/24 |
| pairs-taxi | 196.30 | 111.31 | 186.98 | 1.03× | 0.58× | 18/24 | 1/24 |
| pairs-quantity | 736.64 | 836.28 | 772.44 | 0.98× | 0.92× | 11/24 | 6/24 |
| pairs-regions | 26.40 | 22.53 | 25.80 | 1.02× | 0.86× | 13/24 | 3/24 |
| pairs-engine | 24.66 | 40.86 | 21.05 | 1.13× | 1.84× | 16/24 | 22/24 |
| pairs-counter | 24.62 | 45.72 | 28.84 | 0.95× | 1.85× | 10/24 | 22/24 |
| pairs-refresh | 43.01 | 46.12 | 41.22 | 0.99× | 1.30× | 11/24 | 13/24 |
| distinct-wide | 15.03 | 23.49 | 12.76 | 1.11× | 1.92× | 17/24 | 24/24 |
| distinct-sparse | 8.03 | 7.66 | 7.41 | 0.98× | 1.04× | 11/24 | 13/24 |
| distinct-hot | 10.19 | 20.56 | 9.74 | 1.13× | 2.18× | 19/24 | 24/24 |
| users8 | 9.93 | 26.25 | 10.84 | 0.95× | 2.44× | 8/24 | 23/24 |
| distinct-one | 27.39 | 33.27 | 29.08 | 1.00× | 1.16× | 12/24 | 16/24 |
| report-Q15-8 | 84.02 | 85.72 | 80.55 | 1.02× | 1.08× | 14/24 | 15/24 |

[index48-a](index48-a.csv) · [index48-b](index48-b.csv)

