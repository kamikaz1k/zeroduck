### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 26.75 | 35.21 | 26.92 | 1.04× | 1.26× | 4/8 | 7/8 |
| distinct-hot | 17.40 | 32.57 | 12.60 | 0.99× | 1.99× | 4/8 | 8/8 |
| distinct-sparse | 15.61 | 15.91 | 18.45 | 0.90× | 0.85× | 2/8 | 3/8 |
| distinct-wide | 29.24 | 51.91 | 30.10 | 0.93× | 1.69× | 3/8 | 8/8 |
| report-Q11-8 | 25.06 | 34.70 | 28.21 | 0.85× | 1.22× | 2/8 | 6/8 |
| report-Q14-8 | 149.81 | 215.57 | 153.31 | 0.96× | 1.36× | 3/8 | 6/8 |
| report-Q9-8 | 65.97 | 91.52 | 57.27 | 1.02× | 1.37× | 4/8 | 6/8 |
| pairs-taxi | 224.09 | 159.83 | 120.78 | 2.01× | 1.06× | 8/8 | 4/8 |
| pairs-engine | 28.36 | 43.28 | 24.19 | 1.06× | 1.87× | 5/8 | 7/8 |
| pairs-regions | 30.24 | 27.76 | 27.42 | 1.12× | 1.02× | 6/8 | 4/8 |
| pairs-refresh | 30.54 | 56.04 | 23.47 | 1.32× | 2.01× | 7/8 | 8/8 |
| pairs-shuffled | 25.81 | 35.13 | 23.81 | 1.03× | 1.44× | 6/8 | 7/8 |
| pairs-runs | 7.53 | 17.05 | 7.78 | 0.97× | 2.18× | 3/8 | 8/8 |
| report-Q11-100 | 64.66 | 140.82 | 61.04 | 1.05× | 2.29× | 5/8 | 8/8 |
| report-Q14-100 | 711.72 | 1496.53 | 834.36 | 0.98× | 1.59× | 4/8 | 8/8 |
| report-Q9-100 | 274.78 | 646.02 | 287.95 | 1.09× | 2.08× | 5/8 | 8/8 |

[pre46-ab-b](pre46-ab-b.csv)

