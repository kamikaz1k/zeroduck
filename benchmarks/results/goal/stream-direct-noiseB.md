### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q38 Title ranking | 13.54 | 36.12 | 13.53 | 0.99× | 2.69× | 9/24 | 24/24 |
| Q37 URL ranking | 26.05 | 55.19 | 26.12 | 0.99× | 2.09× | 11/24 | 24/24 |
| mix-dense | 10.61 | 5.83 | 10.82 | 0.98× | 0.53× | 9/24 | 1/24 |
| mix-long | 16.46 | 17.61 | 16.28 | 1.00× | 1.01× | 12/24 | 13/24 |
| report-Q15-8 | 49.37 | 59.42 | 46.77 | 1.05× | 1.25× | 19/24 | 23/24 |
| report-Q14-8 | 45.24 | 73.77 | 43.58 | 1.04× | 1.69× | 21/24 | 24/24 |
| report-Q11-100 | 52.55 | 122.37 | 50.58 | 1.00× | 2.43× | 14/24 | 24/24 |
| report-Q9-100 | 226.52 | 402.65 | 211.65 | 1.03× | 1.93× | 16/24 | 23/24 |
| Q13 phrase ranking | 268.90 | 409.31 | 289.23 | 1.02× | 1.50× | 13/24 | 23/24 |
| Q6 distinct phrases | 260.70 | 430.90 | 260.17 | 0.97× | 1.59× | 8/24 | 21/24 |
| report-Q15-100 | 382.44 | 607.61 | 351.80 | 1.05× | 1.74× | 16/24 | 24/24 |
| report-Q14-100 | 407.39 | 821.01 | 382.95 | 1.08× | 2.18× | 15/24 | 24/24 |

[noise48-b](noise48-b.csv)

