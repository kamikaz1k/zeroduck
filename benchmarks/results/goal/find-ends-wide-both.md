### find-ends-wide versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-short-abac | 2.11 | 5.82 | 3.04 | 0.73× | 2.16× | 1/8 | 8/8 |
| search-short-cba | 2.26 | 10.61 | 2.15 | 1.01× | 4.98× | 4/8 | 8/8 |
| search-labels-réussi | 4.56 | 12.08 | 4.23 | 1.08× | 2.67× | 6/8 | 8/8 |
| search-labels-просмотр | 3.67 | 10.77 | 3.71 | 1.01× | 2.72× | 5/8 | 8/8 |
| search-labels-あい | 4.26 | 11.77 | 4.50 | 0.99× | 2.81× | 3/8 | 8/8 |
| search-labels-done | 3.66 | 21.46 | 3.56 | 1.02× | 5.89× | 6/8 | 8/8 |
| search-labels-state | 5.21 | 13.53 | 4.90 | 1.07× | 2.68× | 7/8 | 8/8 |
| search-labels-pending | 4.65 | 14.00 | 4.24 | 1.07× | 3.22× | 5/8 | 8/8 |
| search-alternating-aac | 4.35 | 64.99 | 4.21 | 1.04× | 15.57× | 8/8 | 8/8 |
| search-alternating-baa | 53.61 | 66.78 | 28.50 | 1.86× | 2.31× | 8/8 | 8/8 |
| search-alternating-abababac | 53.67 | 64.19 | 29.41 | 1.83× | 2.19× | 8/8 | 8/8 |
| search-alternating-abac | 52.49 | 64.89 | 28.45 | 1.85× | 2.25× | 8/8 | 8/8 |
| Q21 URL contains | 451.90 | 1504.31 | 458.30 | 1.02× | 3.46× | 5/8 | 7/8 |
| find-utf8 | 70.15 | 695.30 | 62.40 | 1.03× | 10.30× | 4/8 | 8/8 |
| find-title | 54.99 | 276.06 | 56.94 | 1.05× | 4.76× | 5/8 | 8/8 |
| find-encoded | 35.19 | 105.04 | 33.56 | 1.10× | 3.09× | 7/8 | 8/8 |
| find-rare | 36.36 | 122.19 | 34.44 | 1.05× | 3.52× | 7/8 | 8/8 |
| find-common | 28.89 | 85.44 | 30.78 | 0.96× | 2.63× | 1/8 | 8/8 |
| find-pair | 41.64 | 164.70 | 35.41 | 1.12× | 4.58× | 7/8 | 8/8 |
| find-byte | 27.95 | 92.77 | 28.21 | 0.99× | 3.11× | 2/8 | 8/8 |
| find-url | 38.41 | 114.95 | 36.13 | 1.06× | 3.13× | 7/8 | 8/8 |

[all46b](all46b.csv)

