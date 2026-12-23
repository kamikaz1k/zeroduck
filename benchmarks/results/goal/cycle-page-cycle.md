### cycle-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 246.36 | 507.06 | 245.02 | 0.99× | 1.89× | 18/40 | 39/40 |
| report-Q11-100 | 59.11 | 144.62 | 55.55 | 1.00× | 2.36× | 20/40 | 40/40 |
| report-Q14-100 | 462.55 | 1001.19 | 432.25 | 1.04× | 2.26× | 23/40 | 37/40 |
| report-Q9-8 | 30.47 | 38.40 | 28.59 | 1.04× | 1.32× | 21/40 | 38/40 |
| report-Q11-8 | 10.50 | 14.75 | 10.47 | 0.98× | 1.41× | 18/40 | 40/40 |
| report-Q14-8 | 51.74 | 97.68 | 52.79 | 1.03× | 1.73× | 21/40 | 40/40 |
| pairs-runs | 8.20 | 19.07 | 8.16 | 1.00× | 2.29× | 20/40 | 40/40 |
| pairs-shuffled | 24.59 | 33.80 | 22.03 | 1.15× | 1.57× | 30/40 | 37/40 |
| pairs-taxi | 202.17 | 110.52 | 96.33 | 2.14× | 1.14× | 38/40 | 32/40 |
| pairs-quantity | 670.17 | 676.12 | 753.53 | 0.89× | 0.92× | 13/40 | 17/40 |
| pairs-regions | 23.16 | 18.96 | 19.68 | 1.18× | 0.96× | 38/40 | 15/40 |
| pairs-engine | 25.75 | 43.89 | 22.10 | 1.09× | 1.88× | 26/40 | 39/40 |
| pairs-counter | 19.06 | 41.06 | 18.52 | 1.04× | 2.21× | 24/40 | 40/40 |
| pairs-refresh | 29.14 | 39.29 | 23.37 | 1.26× | 1.70× | 36/40 | 39/40 |
| distinct-wide | 12.09 | 20.45 | 11.48 | 1.01× | 1.93× | 21/40 | 40/40 |
| distinct-sparse | 7.38 | 7.74 | 7.73 | 0.98× | 1.08× | 19/40 | 25/40 |
| distinct-hot | 11.02 | 21.86 | 11.09 | 0.99× | 1.90× | 18/40 | 38/40 |
| users8 | 10.35 | 27.80 | 10.72 | 0.97× | 2.60× | 15/40 | 39/40 |
| distinct-one | 24.41 | 30.71 | 24.08 | 1.00× | 1.25× | 21/40 | 38/40 |
| report-Q15-8 | 55.68 | 73.77 | 57.49 | 0.96× | 1.32× | 16/40 | 35/40 |
| degree-single | 17.93 | 19.15 | 18.15 | 1.00× | 1.06× | 20/40 | 29/40 |
| degree-common | 13.95 | 19.56 | 15.08 | 0.93× | 1.31× | 14/40 | 38/40 |
| degree-unique | 23.22 | 28.40 | 23.19 | 1.01× | 1.26× | 23/40 | 39/40 |

[cycle48-a](cycle48-a.csv) · [cycle48-b](cycle48-b.csv)

