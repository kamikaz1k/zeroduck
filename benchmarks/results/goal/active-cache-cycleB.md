### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.31 | 28.45 | 23.11 | 1.01× | 1.26× | 11/20 | 17/20 |
| degree-common | 13.95 | 20.74 | 14.28 | 0.92× | 1.36× | 9/20 | 18/20 |
| degree-single | 17.62 | 19.98 | 18.64 | 0.95× | 1.08× | 7/20 | 13/20 |
| report-Q15-8 | 54.73 | 72.59 | 52.93 | 1.03× | 1.31× | 13/20 | 18/20 |
| distinct-one | 24.53 | 32.05 | 24.71 | 0.95× | 1.23× | 6/20 | 17/20 |
| users8 | 10.74 | 29.14 | 11.12 | 1.03× | 2.59× | 11/20 | 20/20 |
| distinct-hot | 10.36 | 21.27 | 10.32 | 0.98× | 1.93× | 9/20 | 20/20 |
| distinct-sparse | 6.61 | 7.30 | 6.51 | 0.99× | 1.11× | 10/20 | 15/20 |
| distinct-wide | 12.88 | 20.07 | 10.60 | 1.13× | 1.94× | 12/20 | 20/20 |
| pairs-refresh | 29.94 | 42.60 | 25.72 | 1.19× | 1.60× | 17/20 | 20/20 |
| pairs-counter | 18.55 | 40.21 | 18.95 | 0.89× | 2.04× | 8/20 | 20/20 |
| pairs-engine | 23.79 | 42.29 | 22.19 | 1.08× | 1.92× | 12/20 | 20/20 |
| pairs-regions | 22.20 | 18.19 | 19.15 | 1.19× | 0.96× | 20/20 | 7/20 |
| pairs-quantity | 643.58 | 648.95 | 693.43 | 0.97× | 0.92× | 8/20 | 8/20 |
| pairs-taxi | 202.17 | 107.32 | 91.32 | 2.14× | 1.16× | 20/20 | 18/20 |
| pairs-shuffled | 22.55 | 32.73 | 20.64 | 1.11× | 1.53× | 16/20 | 19/20 |
| pairs-runs | 8.09 | 18.82 | 8.29 | 0.97× | 2.21× | 8/20 | 19/20 |
| report-Q14-8 | 50.43 | 91.49 | 48.95 | 1.01× | 1.77× | 10/20 | 20/20 |
| report-Q11-8 | 10.47 | 14.46 | 10.09 | 1.02× | 1.47× | 11/20 | 18/20 |
| report-Q9-8 | 27.28 | 34.23 | 26.26 | 1.01× | 1.27× | 13/20 | 19/20 |
| report-Q14-100 | 436.74 | 969.70 | 424.28 | 1.00× | 2.29× | 9/20 | 20/20 |
| report-Q11-100 | 53.56 | 128.13 | 51.36 | 1.02× | 2.39× | 11/20 | 20/20 |
| report-Q9-100 | 227.16 | 423.85 | 227.00 | 0.99× | 1.99× | 9/20 | 18/20 |

[cycle48-b](cycle48-b.csv)

