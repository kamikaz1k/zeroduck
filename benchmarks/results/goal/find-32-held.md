### find-32 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-abac | 58.19 | 70.51 | 54.45 | 1.02× | 1.25× | 6/10 | 10/10 |
| search-alternating-abababac | 53.44 | 65.08 | 55.04 | 0.97× | 1.18× | 2/10 | 10/10 |
| search-alternating-baa | 53.23 | 67.49 | 53.28 | 1.00× | 1.27× | 5/10 | 9/10 |
| search-alternating-aac | 4.53 | 67.90 | 4.93 | 0.92× | 13.95× | 4/10 | 10/10 |
| search-labels-pending | 3.52 | 11.33 | 4.44 | 0.90× | 2.77× | 1/10 | 10/10 |
| search-labels-state | 4.30 | 12.76 | 4.00 | 1.07× | 3.21× | 7/10 | 10/10 |
| search-labels-done | 3.97 | 22.38 | 4.57 | 0.97× | 5.22× | 3/10 | 10/10 |
| search-labels-あい | 3.55 | 10.93 | 3.52 | 1.02× | 3.04× | 6/10 | 10/10 |
| search-labels-просмотр | 3.64 | 10.16 | 3.48 | 1.04× | 2.86× | 9/10 | 10/10 |
| search-labels-réussi | 3.54 | 11.40 | 3.44 | 1.03× | 3.30× | 9/10 | 10/10 |
| search-short-cba | 2.03 | 9.68 | 1.96 | 1.04× | 4.82× | 8/10 | 10/10 |
| search-short-abac | 1.89 | 6.45 | 2.10 | 0.89× | 2.91× | 2/10 | 10/10 |
| find-url | 39.50 | 113.41 | 36.95 | 1.06× | 3.05× | 9/10 | 10/10 |
| find-byte | 28.91 | 91.88 | 30.54 | 0.98× | 3.14× | 3/10 | 10/10 |
| find-pair | 38.46 | 166.83 | 38.68 | 1.02× | 4.53× | 5/10 | 10/10 |
| find-common | 29.42 | 92.88 | 32.73 | 0.95× | 2.75× | 2/10 | 10/10 |
| find-rare | 37.41 | 131.24 | 35.85 | 1.06× | 3.51× | 7/10 | 10/10 |
| find-encoded | 38.97 | 119.20 | 33.31 | 1.08× | 3.27× | 7/10 | 10/10 |
| find-title | 57.05 | 281.07 | 54.15 | 1.07× | 5.21× | 9/10 | 10/10 |
| find-utf8 | 56.95 | 563.45 | 57.13 | 1.02× | 9.95× | 8/10 | 10/10 |
| Q21 URL contains | 397.61 | 1225.18 | 386.66 | 1.02× | 2.88× | 8/10 | 10/10 |

[substrings46](substrings46.csv)

