### append-stream versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.01 | 489.68 | 224.53 | 0.96× | 1.96× | 8/20 | 19/20 |
| report-Q11-100 | 51.08 | 117.09 | 51.36 | 1.00× | 2.29× | 9/20 | 20/20 |
| report-Q14-100 | 414.87 | 1038.82 | 403.24 | 1.06× | 2.32× | 11/20 | 20/20 |
| report-Q9-8 | 29.40 | 37.46 | 30.76 | 0.97× | 1.20× | 10/20 | 18/20 |
| report-Q11-8 | 9.16 | 13.84 | 9.66 | 1.00× | 1.53× | 10/20 | 19/20 |
| report-Q14-8 | 47.64 | 79.70 | 46.57 | 1.04× | 1.69× | 15/20 | 20/20 |
| pairs-runs | 8.12 | 17.44 | 9.51 | 0.99× | 2.21× | 9/20 | 20/20 |
| pairs-shuffled | 23.25 | 31.88 | 21.46 | 1.11× | 1.37× | 15/20 | 18/20 |
| pairs-taxi | 183.80 | 101.62 | 184.18 | 1.02× | 0.57× | 12/20 | 0/20 |
| pairs-quantity | 596.89 | 612.40 | 681.05 | 0.90× | 0.85× | 6/20 | 4/20 |
| pairs-regions | 22.87 | 18.13 | 23.62 | 0.94× | 0.77× | 5/20 | 2/20 |
| pairs-engine | 20.62 | 37.81 | 20.42 | 1.01× | 1.74× | 12/20 | 20/20 |
| pairs-counter | 17.43 | 34.32 | 18.87 | 1.00× | 1.87× | 10/20 | 19/20 |
| pairs-refresh | 25.40 | 36.18 | 26.67 | 1.00× | 1.36× | 9/20 | 18/20 |
| distinct-wide | 11.26 | 20.15 | 11.17 | 0.93× | 1.92× | 9/20 | 20/20 |
| distinct-sparse | 5.96 | 6.47 | 5.96 | 1.00× | 1.05× | 10/20 | 13/20 |
| distinct-hot | 9.64 | 18.90 | 9.88 | 0.95× | 1.95× | 9/20 | 20/20 |
| users8 | 9.69 | 24.28 | 9.46 | 1.05× | 2.56× | 12/20 | 20/20 |
| distinct-one | 24.20 | 30.05 | 23.69 | 1.04× | 1.25× | 13/20 | 18/20 |
| report-Q15-8 | 48.95 | 60.29 | 48.90 | 0.99× | 1.25× | 9/20 | 20/20 |

[append48-a](append48-a.csv)

