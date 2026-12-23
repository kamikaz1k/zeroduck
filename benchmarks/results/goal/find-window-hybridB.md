### find-window versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-aaa | 5.08 | 78.38 | 4.67 | 1.05× | 16.46× | 6/8 | 8/8 |
| search-alternating-aaaaa | 4.71 | 72.09 | 4.41 | 1.06× | 16.31× | 6/8 | 8/8 |
| search-alternating-aaab | 4.47 | 65.15 | 4.31 | 1.03× | 15.13× | 4/8 | 8/8 |
| search-alternating-abaaab | 52.81 | 63.17 | 4.17 | 12.76× | 15.12× | 8/8 | 8/8 |
| search-alternating-bbb | 4.47 | 63.97 | 4.35 | 1.09× | 15.34× | 6/8 | 8/8 |
| search-short-aca | 1.78 | 4.88 | 1.95 | 0.91× | 2.50× | 0/8 | 8/8 |
| search-short-abaaaaac | 6.17 | 12.88 | 2.38 | 2.57× | 5.46× | 8/8 | 8/8 |
| search-labels-penXing | 14.05 | 21.92 | 4.27 | 3.24× | 5.05× | 8/8 | 8/8 |
| search-labels-просмотр | 3.65 | 10.43 | 3.54 | 1.03× | 2.84× | 6/8 | 8/8 |
| search-labels-réussi | 5.40 | 16.93 | 5.90 | 0.99× | 3.04× | 4/8 | 8/8 |
| search-short-cba | 2.44 | 12.71 | 2.51 | 0.89× | 4.55× | 2/8 | 8/8 |
| search-short-abac | 1.78 | 4.46 | 2.00 | 0.88× | 2.22× | 0/8 | 8/8 |
| find-url | 47.93 | 151.88 | 45.09 | 1.08× | 3.15× | 5/8 | 8/8 |
| find-byte | 33.46 | 96.45 | 33.48 | 0.87× | 2.74× | 2/8 | 8/8 |
| find-pair | 40.49 | 193.13 | 38.69 | 1.04× | 5.05× | 5/8 | 8/8 |
| find-common | 32.77 | 103.89 | 35.36 | 0.96× | 2.85× | 2/8 | 8/8 |
| find-rare | 40.93 | 126.84 | 35.61 | 1.06× | 3.52× | 5/8 | 8/8 |
| find-encoded | 36.05 | 104.75 | 34.34 | 1.05× | 3.07× | 7/8 | 8/8 |
| find-title | 59.27 | 292.28 | 57.24 | 1.06× | 5.04× | 6/8 | 8/8 |
| find-utf8 | 61.35 | 609.17 | 60.42 | 0.98× | 9.61× | 4/8 | 8/8 |
| Q21 URL contains | 401.37 | 1236.09 | 371.84 | 1.11× | 3.28× | 6/8 | 8/8 |

[find46-hybrid-b](find46-hybrid-b.csv)

