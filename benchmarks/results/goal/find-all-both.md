### find-all versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-short-abac | 2.11 | 5.82 | 3.34 | 0.64× | 2.14× | 1/8 | 7/8 |
| search-short-cba | 2.26 | 10.61 | 2.25 | 1.00× | 4.58× | 4/8 | 8/8 |
| search-labels-réussi | 4.56 | 12.08 | 4.37 | 1.05× | 2.66× | 5/8 | 8/8 |
| search-labels-просмотр | 3.67 | 10.77 | 3.58 | 1.06× | 2.91× | 7/8 | 8/8 |
| search-labels-あい | 4.26 | 11.77 | 4.74 | 0.98× | 2.64× | 3/8 | 8/8 |
| search-labels-done | 3.66 | 21.46 | 3.56 | 1.01× | 5.98× | 4/8 | 8/8 |
| search-labels-state | 5.21 | 13.53 | 4.85 | 1.12× | 2.92× | 6/8 | 8/8 |
| search-labels-pending | 4.65 | 14.00 | 4.46 | 1.04× | 3.11× | 5/8 | 7/8 |
| search-alternating-aac | 4.35 | 64.99 | 3.97 | 1.10× | 16.30× | 8/8 | 8/8 |
| search-alternating-baa | 53.61 | 66.78 | 4.32 | 12.48× | 15.91× | 8/8 | 8/8 |
| search-alternating-abababac | 53.67 | 64.19 | 4.12 | 12.89× | 15.61× | 8/8 | 8/8 |
| search-alternating-abac | 52.49 | 64.89 | 4.08 | 13.01× | 15.67× | 8/8 | 8/8 |
| Q21 URL contains | 451.90 | 1504.31 | 412.30 | 1.11× | 3.14× | 6/8 | 8/8 |
| find-utf8 | 70.15 | 695.30 | 71.76 | 0.92× | 8.94× | 4/8 | 8/8 |
| find-title | 54.99 | 276.06 | 60.53 | 0.95× | 4.51× | 3/8 | 8/8 |
| find-encoded | 35.19 | 105.04 | 32.01 | 1.10× | 3.15× | 8/8 | 8/8 |
| find-rare | 36.36 | 122.19 | 34.48 | 1.05× | 3.54× | 7/8 | 8/8 |
| find-common | 28.89 | 85.44 | 31.36 | 0.96× | 2.68× | 2/8 | 8/8 |
| find-pair | 41.64 | 164.70 | 35.15 | 1.10× | 4.60× | 7/8 | 8/8 |
| find-byte | 27.95 | 92.77 | 28.32 | 0.98× | 3.21× | 2/8 | 8/8 |
| find-url | 38.41 | 114.95 | 35.56 | 1.13× | 3.26× | 6/8 | 8/8 |

[all46b](all46b.csv)

