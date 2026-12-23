### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 381.47 | 887.37 | 367.71 | 1.07× | 2.36× | 19/24 | 24/24 |
| report-Q15-100 | 362.43 | 587.38 | 352.17 | 1.07× | 1.68× | 17/24 | 22/24 |
| Q6 distinct phrases | 239.62 | 370.36 | 238.27 | 1.01× | 1.56× | 16/24 | 24/24 |
| Q13 phrase ranking | 260.07 | 394.95 | 261.58 | 1.01× | 1.51× | 13/24 | 23/24 |
| report-Q9-100 | 211.99 | 407.97 | 215.32 | 0.98× | 1.82× | 8/24 | 22/24 |
| report-Q11-100 | 51.70 | 120.53 | 53.08 | 1.00× | 2.32× | 11/24 | 23/24 |
| report-Q14-8 | 48.42 | 87.28 | 47.19 | 1.04× | 1.68× | 16/24 | 24/24 |
| report-Q15-8 | 53.95 | 62.09 | 49.16 | 1.05× | 1.25× | 21/24 | 21/24 |
| mix-long | 16.19 | 16.63 | 16.30 | 1.02× | 1.00× | 14/24 | 13/24 |
| mix-dense | 10.70 | 5.55 | 10.52 | 1.00× | 0.52× | 12/24 | 0/24 |
| Q37 URL ranking | 25.84 | 56.24 | 25.96 | 0.99× | 2.19× | 9/24 | 24/24 |
| Q38 Title ranking | 13.01 | 34.27 | 13.09 | 1.01× | 2.60× | 13/24 | 24/24 |

[noise48-a](noise48-a.csv)

