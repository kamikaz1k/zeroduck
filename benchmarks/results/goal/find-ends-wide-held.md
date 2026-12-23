### find-ends-wide versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-abac | 58.19 | 70.51 | 30.41 | 1.84× | 2.29× | 10/10 | 10/10 |
| search-alternating-abababac | 53.44 | 65.08 | 29.09 | 1.84× | 2.23× | 10/10 | 10/10 |
| search-alternating-baa | 53.23 | 67.49 | 28.46 | 1.84× | 2.38× | 10/10 | 10/10 |
| search-alternating-aac | 4.53 | 67.90 | 4.18 | 1.05× | 16.02× | 10/10 | 10/10 |
| search-labels-pending | 3.52 | 11.33 | 3.54 | 1.03× | 3.25× | 6/10 | 10/10 |
| search-labels-state | 4.30 | 12.76 | 4.00 | 1.10× | 3.12× | 7/10 | 10/10 |
| search-labels-done | 3.97 | 22.38 | 4.25 | 1.00× | 5.46× | 5/10 | 10/10 |
| search-labels-あい | 3.55 | 10.93 | 3.59 | 0.99× | 3.05× | 4/10 | 10/10 |
| search-labels-просмотр | 3.64 | 10.16 | 3.59 | 1.03× | 2.86× | 7/10 | 10/10 |
| search-labels-réussi | 3.54 | 11.40 | 3.54 | 1.01× | 3.26× | 7/10 | 10/10 |
| search-short-cba | 2.03 | 9.68 | 2.01 | 1.01× | 4.72× | 5/10 | 10/10 |
| search-short-abac | 1.89 | 6.45 | 1.95 | 0.99× | 3.18× | 5/10 | 10/10 |
| find-url | 39.50 | 113.41 | 35.17 | 1.16× | 3.24× | 10/10 | 10/10 |
| find-byte | 28.91 | 91.88 | 29.23 | 0.99× | 3.02× | 3/10 | 10/10 |
| find-pair | 38.46 | 166.83 | 34.59 | 1.08× | 4.62× | 8/10 | 10/10 |
| find-common | 29.42 | 92.88 | 30.72 | 0.97× | 2.96× | 2/10 | 10/10 |
| find-rare | 37.41 | 131.24 | 37.45 | 1.05× | 3.52× | 6/10 | 10/10 |
| find-encoded | 38.97 | 119.20 | 36.73 | 1.07× | 3.32× | 6/10 | 10/10 |
| find-title | 57.05 | 281.07 | 52.38 | 1.07× | 5.14× | 9/10 | 10/10 |
| find-utf8 | 56.95 | 563.45 | 62.30 | 0.91× | 8.85× | 1/10 | 10/10 |
| Q21 URL contains | 397.61 | 1225.18 | 412.78 | 0.99× | 2.87× | 5/10 | 10/10 |

[substrings46](substrings46.csv)

