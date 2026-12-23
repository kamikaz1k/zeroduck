### find-word versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-abac | 58.19 | 70.51 | 70.76 | 0.78× | 0.94× | 1/10 | 4/10 |
| search-alternating-abababac | 53.44 | 65.08 | 72.68 | 0.74× | 0.89× | 0/10 | 1/10 |
| search-alternating-baa | 53.23 | 67.49 | 70.21 | 0.75× | 0.96× | 0/10 | 3/10 |
| search-alternating-aac | 4.53 | 67.90 | 4.22 | 1.09× | 16.17× | 8/10 | 10/10 |
| search-labels-pending | 3.52 | 11.33 | 3.61 | 1.04× | 3.32× | 7/10 | 10/10 |
| search-labels-state | 4.30 | 12.76 | 3.91 | 1.03× | 3.20× | 7/10 | 10/10 |
| search-labels-done | 3.97 | 22.38 | 4.44 | 0.99× | 5.37× | 5/10 | 10/10 |
| search-labels-あい | 3.55 | 10.93 | 3.45 | 1.03× | 3.17× | 8/10 | 10/10 |
| search-labels-просмотр | 3.64 | 10.16 | 3.50 | 1.04× | 2.86× | 10/10 | 10/10 |
| search-labels-réussi | 3.54 | 11.40 | 3.43 | 1.03× | 3.28× | 9/10 | 10/10 |
| search-short-cba | 2.03 | 9.68 | 1.94 | 1.05× | 4.96× | 9/10 | 10/10 |
| search-short-abac | 1.89 | 6.45 | 2.04 | 0.95× | 3.14× | 4/10 | 10/10 |
| find-url | 39.50 | 113.41 | 37.01 | 1.06× | 3.01× | 8/10 | 10/10 |
| find-byte | 28.91 | 91.88 | 29.46 | 1.00× | 3.08× | 6/10 | 10/10 |
| find-pair | 38.46 | 166.83 | 33.68 | 1.12× | 4.84× | 10/10 | 10/10 |
| find-common | 29.42 | 92.88 | 30.81 | 0.95× | 2.72× | 1/10 | 10/10 |
| find-rare | 37.41 | 131.24 | 34.76 | 1.08× | 3.69× | 9/10 | 10/10 |
| find-encoded | 38.97 | 119.20 | 33.16 | 1.13× | 3.60× | 9/10 | 10/10 |
| find-title | 57.05 | 281.07 | 52.55 | 1.08× | 5.13× | 8/10 | 10/10 |
| find-utf8 | 56.95 | 563.45 | 56.98 | 1.02× | 9.74× | 5/10 | 10/10 |
| Q21 URL contains | 397.61 | 1225.18 | 449.82 | 0.97× | 2.88× | 5/10 | 10/10 |

[substrings46](substrings46.csv)

