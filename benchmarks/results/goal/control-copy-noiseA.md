### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 381.47 | 887.37 | 382.61 | 1.00× | 2.06× | 12/24 | 24/24 |
| report-Q15-100 | 362.43 | 587.38 | 371.02 | 0.98× | 1.53× | 11/24 | 22/24 |
| Q6 distinct phrases | 239.62 | 370.36 | 243.55 | 1.01× | 1.53× | 13/24 | 23/24 |
| Q13 phrase ranking | 260.07 | 394.95 | 263.25 | 1.02× | 1.52× | 14/24 | 22/24 |
| report-Q9-100 | 211.99 | 407.97 | 213.45 | 1.00× | 1.89× | 12/24 | 23/24 |
| report-Q11-100 | 51.70 | 120.53 | 52.48 | 1.01× | 2.30× | 13/24 | 24/24 |
| report-Q14-8 | 48.42 | 87.28 | 48.02 | 1.02× | 1.63× | 13/24 | 22/24 |
| report-Q15-8 | 53.95 | 62.09 | 50.28 | 1.02× | 1.20× | 13/24 | 21/24 |
| mix-long | 16.19 | 16.63 | 16.19 | 1.02× | 0.99× | 14/24 | 11/24 |
| mix-dense | 10.70 | 5.55 | 10.56 | 1.00× | 0.52× | 10/24 | 0/24 |
| Q37 URL ranking | 25.84 | 56.24 | 25.75 | 1.01× | 2.17× | 12/24 | 24/24 |
| Q38 Title ranking | 13.01 | 34.27 | 12.99 | 0.99× | 2.56× | 9/24 | 22/24 |

[noise48-a](noise48-a.csv)

