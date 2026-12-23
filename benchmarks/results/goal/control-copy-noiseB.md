### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q38 Title ranking | 13.54 | 36.12 | 13.96 | 0.97× | 2.57× | 7/24 | 23/24 |
| Q37 URL ranking | 26.05 | 55.19 | 26.22 | 1.01× | 2.05× | 13/24 | 24/24 |
| mix-dense | 10.61 | 5.83 | 10.60 | 1.00× | 0.54× | 13/24 | 1/24 |
| mix-long | 16.46 | 17.61 | 16.43 | 1.00× | 1.02× | 12/24 | 15/24 |
| report-Q15-8 | 49.37 | 59.42 | 50.24 | 0.99× | 1.17× | 9/24 | 22/24 |
| report-Q14-8 | 45.24 | 73.77 | 44.94 | 1.01× | 1.64× | 15/24 | 24/24 |
| report-Q11-100 | 52.55 | 122.37 | 53.11 | 1.01× | 2.37× | 13/24 | 24/24 |
| report-Q9-100 | 226.52 | 402.65 | 217.92 | 1.03× | 1.87× | 15/24 | 24/24 |
| Q13 phrase ranking | 268.90 | 409.31 | 262.01 | 1.02× | 1.50× | 14/24 | 23/24 |
| Q6 distinct phrases | 260.70 | 430.90 | 276.35 | 0.98× | 1.50× | 10/24 | 23/24 |
| report-Q15-100 | 382.44 | 607.61 | 356.39 | 1.04× | 1.68× | 14/24 | 24/24 |
| report-Q14-100 | 407.39 | 821.01 | 388.59 | 1.02× | 2.16× | 13/24 | 23/24 |

[noise48-b](noise48-b.csv)

