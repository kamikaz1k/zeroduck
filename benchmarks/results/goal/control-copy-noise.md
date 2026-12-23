### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 387.81 | 878.71 | 386.62 | 1.01× | 2.11× | 25/48 | 47/48 |
| report-Q15-100 | 364.58 | 599.64 | 362.69 | 1.01× | 1.61× | 25/48 | 46/48 |
| Q6 distinct phrases | 248.49 | 397.28 | 251.34 | 0.99× | 1.52× | 23/48 | 46/48 |
| Q13 phrase ranking | 264.43 | 403.73 | 262.56 | 1.02× | 1.52× | 28/48 | 45/48 |
| report-Q9-100 | 216.48 | 403.33 | 215.78 | 1.01× | 1.88× | 27/48 | 47/48 |
| report-Q11-100 | 52.55 | 121.16 | 53.11 | 1.01× | 2.36× | 26/48 | 48/48 |
| report-Q14-8 | 46.06 | 74.22 | 45.40 | 1.01× | 1.64× | 28/48 | 46/48 |
| report-Q15-8 | 50.46 | 61.81 | 50.24 | 1.00× | 1.19× | 22/48 | 43/48 |
| mix-long | 16.39 | 16.86 | 16.27 | 1.01× | 1.02× | 26/48 | 26/48 |
| mix-dense | 10.64 | 5.63 | 10.57 | 1.00× | 0.52× | 23/48 | 1/48 |
| Q37 URL ranking | 25.92 | 55.66 | 25.96 | 1.01× | 2.13× | 25/48 | 48/48 |
| Q38 Title ranking | 13.04 | 34.84 | 13.39 | 0.98× | 2.57× | 16/48 | 45/48 |

[noise48-a](noise48-a.csv) · [noise48-b](noise48-b.csv)

