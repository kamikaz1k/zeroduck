### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 234.30 | 442.75 | 239.76 | 0.99× | 1.92× | 11/24 | 24/24 |
| report-Q11-100 | 53.56 | 145.56 | 53.01 | 1.02× | 2.68× | 16/24 | 24/24 |
| report-Q14-100 | 519.71 | 1154.53 | 570.67 | 0.99× | 2.23× | 12/24 | 21/24 |
| report-Q9-8 | 30.61 | 39.30 | 32.56 | 1.00× | 1.26× | 11/24 | 19/24 |
| report-Q11-8 | 10.51 | 14.51 | 10.43 | 0.96× | 1.41× | 10/24 | 24/24 |
| report-Q14-8 | 46.47 | 81.32 | 46.99 | 0.99× | 1.66× | 11/24 | 24/24 |
| pairs-runs | 8.20 | 18.15 | 8.13 | 1.03× | 2.28× | 15/24 | 24/24 |
| pairs-shuffled | 22.46 | 29.61 | 21.06 | 1.07× | 1.43× | 20/24 | 24/24 |
| pairs-taxi | 196.30 | 111.31 | 186.76 | 1.06× | 0.59× | 17/24 | 2/24 |
| pairs-quantity | 736.64 | 836.28 | 784.09 | 0.92× | 0.81× | 9/24 | 5/24 |
| pairs-regions | 26.40 | 22.53 | 26.95 | 1.01× | 0.87× | 12/24 | 3/24 |
| pairs-engine | 24.66 | 40.86 | 23.11 | 1.05× | 1.69× | 15/24 | 23/24 |
| pairs-counter | 24.62 | 45.72 | 24.47 | 0.96× | 1.91× | 9/24 | 21/24 |
| pairs-refresh | 43.01 | 46.12 | 37.54 | 1.09× | 1.28× | 16/24 | 19/24 |
| distinct-wide | 15.03 | 23.49 | 13.37 | 1.06× | 1.68× | 14/24 | 23/24 |
| distinct-sparse | 8.03 | 7.66 | 7.11 | 1.04× | 1.10× | 15/24 | 16/24 |
| distinct-hot | 10.19 | 20.56 | 10.10 | 1.01× | 2.03× | 13/24 | 23/24 |
| users8 | 9.93 | 26.25 | 10.34 | 1.00× | 2.53× | 10/24 | 24/24 |
| distinct-one | 27.39 | 33.27 | 26.49 | 1.02× | 1.23× | 12/24 | 21/24 |
| report-Q15-8 | 84.02 | 85.72 | 81.88 | 1.10× | 1.19× | 13/24 | 18/24 |

[index48-a](index48-a.csv) · [index48-b](index48-b.csv)

