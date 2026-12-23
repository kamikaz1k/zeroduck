### find-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-aaa | 5.08 | 78.38 | 5.52 | 1.04× | 14.66× | 5/8 | 8/8 |
| search-alternating-aaaaa | 4.71 | 72.09 | 4.43 | 1.01× | 15.77× | 4/8 | 8/8 |
| search-alternating-aaab | 4.47 | 65.15 | 4.19 | 1.07× | 15.67× | 8/8 | 8/8 |
| search-alternating-abaaab | 52.81 | 63.17 | 4.12 | 12.94× | 15.49× | 8/8 | 8/8 |
| search-alternating-bbb | 4.47 | 63.97 | 4.09 | 1.10× | 15.64× | 7/8 | 8/8 |
| search-short-aca | 1.78 | 4.88 | 2.02 | 0.89× | 2.40× | 0/8 | 8/8 |
| search-short-abaaaaac | 6.17 | 12.88 | 2.32 | 2.64× | 5.58× | 8/8 | 8/8 |
| search-labels-penXing | 14.05 | 21.92 | 4.00 | 3.49× | 5.54× | 8/8 | 8/8 |
| search-labels-просмотр | 3.65 | 10.43 | 3.55 | 1.03× | 2.96× | 7/8 | 8/8 |
| search-labels-réussi | 5.40 | 16.93 | 5.27 | 1.08× | 3.04× | 6/8 | 8/8 |
| search-short-cba | 2.44 | 12.71 | 2.39 | 1.00× | 5.16× | 5/8 | 8/8 |
| search-short-abac | 1.78 | 4.46 | 1.97 | 0.89× | 2.32× | 0/8 | 8/8 |
| find-url | 47.93 | 151.88 | 41.76 | 1.14× | 3.63× | 7/8 | 8/8 |
| find-byte | 33.46 | 96.45 | 32.02 | 0.98× | 3.18× | 3/8 | 8/8 |
| find-pair | 40.49 | 193.13 | 38.44 | 1.01× | 4.56× | 4/8 | 8/8 |
| find-common | 32.77 | 103.89 | 39.33 | 0.91× | 2.77× | 2/8 | 8/8 |
| find-rare | 40.93 | 126.84 | 36.73 | 1.11× | 3.45× | 6/8 | 8/8 |
| find-encoded | 36.05 | 104.75 | 32.57 | 1.11× | 3.23× | 8/8 | 8/8 |
| find-title | 59.27 | 292.28 | 56.95 | 1.05× | 4.98× | 5/8 | 8/8 |
| find-utf8 | 61.35 | 609.17 | 56.58 | 1.02× | 10.36× | 6/8 | 8/8 |
| Q21 URL contains | 401.37 | 1236.09 | 374.21 | 1.07× | 3.16× | 6/8 | 7/8 |

[find46-hybrid-b](find46-hybrid-b.csv)

