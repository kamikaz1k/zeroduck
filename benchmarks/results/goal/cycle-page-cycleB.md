### cycle-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.31 | 28.45 | 23.11 | 1.03× | 1.26× | 13/20 | 19/20 |
| degree-common | 13.95 | 20.74 | 14.75 | 0.93× | 1.36× | 8/20 | 19/20 |
| degree-single | 17.62 | 19.98 | 18.01 | 0.99× | 1.13× | 10/20 | 14/20 |
| report-Q15-8 | 54.73 | 72.59 | 56.30 | 0.98× | 1.34× | 9/20 | 17/20 |
| distinct-one | 24.53 | 32.05 | 25.22 | 0.95× | 1.26× | 8/20 | 18/20 |
| users8 | 10.74 | 29.14 | 10.88 | 1.00× | 2.74× | 10/20 | 19/20 |
| distinct-hot | 10.36 | 21.27 | 11.00 | 0.93× | 1.83× | 6/20 | 19/20 |
| distinct-sparse | 6.61 | 7.30 | 6.83 | 0.98× | 1.06× | 9/20 | 12/20 |
| distinct-wide | 12.88 | 20.07 | 11.41 | 1.18× | 1.83× | 13/20 | 20/20 |
| pairs-refresh | 29.94 | 42.60 | 24.76 | 1.22× | 1.68× | 18/20 | 20/20 |
| pairs-counter | 18.55 | 40.21 | 16.78 | 1.08× | 2.21× | 13/20 | 20/20 |
| pairs-engine | 23.79 | 42.29 | 21.81 | 1.09× | 1.93× | 14/20 | 20/20 |
| pairs-regions | 22.20 | 18.19 | 19.56 | 1.14× | 0.90× | 19/20 | 6/20 |
| pairs-quantity | 643.58 | 648.95 | 791.79 | 0.88× | 0.91× | 5/20 | 8/20 |
| pairs-taxi | 202.17 | 107.32 | 95.40 | 2.20× | 1.14× | 20/20 | 16/20 |
| pairs-shuffled | 22.55 | 32.73 | 21.67 | 1.11× | 1.50× | 14/20 | 19/20 |
| pairs-runs | 8.09 | 18.82 | 8.52 | 1.00× | 2.21× | 10/20 | 20/20 |
| report-Q14-8 | 50.43 | 91.49 | 51.76 | 0.96× | 1.71× | 7/20 | 20/20 |
| report-Q11-8 | 10.47 | 14.46 | 10.47 | 0.98× | 1.37× | 8/20 | 20/20 |
| report-Q9-8 | 27.28 | 34.23 | 26.35 | 1.07× | 1.31× | 11/20 | 20/20 |
| report-Q14-100 | 436.74 | 969.70 | 405.51 | 1.11× | 2.40× | 15/20 | 18/20 |
| report-Q11-100 | 53.56 | 128.13 | 51.54 | 1.03× | 2.44× | 11/20 | 20/20 |
| report-Q9-100 | 227.16 | 423.85 | 235.86 | 0.97× | 1.82× | 8/20 | 20/20 |

[cycle48-b](cycle48-b.csv)

