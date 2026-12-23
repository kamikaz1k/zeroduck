### log-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.24 | 7.12 | 7.60 | 0.91× | 0.95× | 3/10 | 2/10 |
| distinct-wide | 15.59 | 18.91 | 17.02 | 0.88× | 1.14× | 2/10 | 9/10 |
| distinct-one | 25.64 | 29.59 | 25.36 | 1.01× | 1.11× | 6/10 | 10/10 |
| distinct-hot | 10.28 | 19.41 | 10.13 | 1.02× | 1.96× | 7/10 | 10/10 |
| pairs-engine | 23.88 | 36.96 | 22.96 | 1.03× | 1.58× | 8/10 | 10/10 |
| pairs-counter | 18.88 | 33.06 | 19.15 | 0.99× | 1.72× | 4/10 | 10/10 |
| pairs-refresh | 27.29 | 36.04 | 23.57 | 1.15× | 1.52× | 9/10 | 9/10 |
| pairs-regions | 23.38 | 17.83 | 20.41 | 1.16× | 0.87× | 10/10 | 0/10 |
| pairs-taxi | 180.40 | 97.20 | 129.47 | 1.43× | 0.77× | 10/10 | 0/10 |
| pairs-shuffled | 21.81 | 32.90 | 22.22 | 0.97× | 1.39× | 4/10 | 8/10 |
| pairs-runs | 8.31 | 16.78 | 8.38 | 0.99× | 1.99× | 5/10 | 10/10 |
| report-Q14-8 | 53.14 | 81.25 | 55.24 | 0.97× | 1.49× | 4/10 | 10/10 |
| report-Q11-8 | 10.00 | 13.83 | 10.42 | 0.97× | 1.30× | 4/10 | 10/10 |
| report-Q9-8 | 29.48 | 33.23 | 29.76 | 0.98× | 1.13× | 3/10 | 10/10 |
| report-Q9-100 | 274.34 | 552.05 | 258.24 | 0.99× | 1.77× | 5/10 | 10/10 |

[dense46b](dense46b.csv)

