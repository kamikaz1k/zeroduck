### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 387.81 | 878.71 | 372.58 | 1.07× | 2.26× | 34/48 | 48/48 |
| report-Q15-100 | 364.58 | 599.64 | 352.12 | 1.07× | 1.69× | 33/48 | 46/48 |
| Q6 distinct phrases | 248.49 | 397.28 | 245.60 | 1.00× | 1.56× | 24/48 | 45/48 |
| Q13 phrase ranking | 264.43 | 403.73 | 269.22 | 1.02× | 1.50× | 26/48 | 46/48 |
| report-Q9-100 | 216.48 | 403.33 | 213.38 | 1.00× | 1.89× | 24/48 | 45/48 |
| report-Q11-100 | 52.55 | 121.16 | 51.93 | 1.00× | 2.37× | 25/48 | 47/48 |
| report-Q14-8 | 46.06 | 74.22 | 43.97 | 1.04× | 1.68× | 37/48 | 48/48 |
| report-Q15-8 | 50.46 | 61.81 | 48.16 | 1.05× | 1.25× | 40/48 | 44/48 |
| mix-long | 16.39 | 16.86 | 16.30 | 1.01× | 1.00× | 26/48 | 26/48 |
| mix-dense | 10.64 | 5.63 | 10.73 | 0.99× | 0.53× | 21/48 | 1/48 |
| Q37 URL ranking | 25.92 | 55.66 | 26.08 | 0.99× | 2.10× | 20/48 | 48/48 |
| Q38 Title ranking | 13.04 | 34.84 | 13.20 | 0.99× | 2.64× | 22/48 | 48/48 |

[noise48-a](noise48-a.csv) · [noise48-b](noise48-b.csv)

