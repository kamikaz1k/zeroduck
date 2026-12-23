### find-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 570.27 | 1873.42 | 419.67 | 1.22× | 3.89× | 6/8 | 8/8 |
| find-utf8 | 69.22 | 664.11 | 66.67 | 1.05× | 10.88× | 4/8 | 8/8 |
| find-title | 65.54 | 266.86 | 57.79 | 1.05× | 4.61× | 6/8 | 8/8 |
| find-encoded | 36.44 | 107.90 | 33.63 | 1.09× | 3.22× | 7/8 | 8/8 |
| find-rare | 37.44 | 123.46 | 33.95 | 1.12× | 3.60× | 8/8 | 8/8 |
| find-common | 31.24 | 88.50 | 30.95 | 0.99× | 2.84× | 4/8 | 8/8 |
| find-pair | 55.41 | 187.55 | 43.04 | 1.20× | 4.65× | 5/8 | 8/8 |
| find-byte | 31.92 | 100.10 | 32.77 | 0.98× | 3.02× | 4/8 | 8/8 |
| find-url | 39.67 | 118.83 | 35.48 | 1.12× | 3.34× | 6/8 | 8/8 |
| search-short-abac | 2.29 | 5.68 | 2.66 | 0.86× | 2.11× | 2/8 | 8/8 |
| search-short-cba | 2.24 | 10.69 | 2.25 | 0.99× | 4.73× | 3/8 | 8/8 |
| search-labels-réussi | 4.78 | 14.35 | 5.05 | 0.95× | 3.14× | 2/8 | 8/8 |
| search-labels-просмотр | 4.55 | 10.35 | 4.22 | 1.07× | 2.45× | 7/8 | 8/8 |
| search-labels-penXing | 14.44 | 21.74 | 4.07 | 3.42× | 5.43× | 8/8 | 8/8 |
| search-short-abaaaaac | 6.30 | 13.43 | 2.44 | 2.60× | 5.45× | 8/8 | 8/8 |
| search-short-aca | 2.38 | 6.48 | 2.43 | 0.97× | 2.55× | 3/8 | 8/8 |
| search-alternating-bbb | 4.35 | 65.57 | 4.32 | 1.06× | 16.16× | 6/8 | 8/8 |
| search-alternating-abaaab | 53.53 | 64.66 | 4.18 | 12.67× | 15.44× | 8/8 | 8/8 |
| search-alternating-aaab | 5.83 | 74.90 | 5.10 | 1.08× | 15.19× | 7/8 | 8/8 |
| search-alternating-aaaaa | 5.47 | 75.55 | 5.18 | 1.01× | 14.84× | 4/8 | 8/8 |
| search-alternating-aaa | 4.48 | 65.05 | 4.26 | 1.05× | 15.19× | 7/8 | 8/8 |

[find46-hybrid-a](find46-hybrid-a.csv)

