### find-window versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 570.27 | 1873.42 | 503.30 | 1.27× | 3.46× | 6/8 | 8/8 |
| find-utf8 | 69.22 | 664.11 | 61.54 | 1.00× | 11.55× | 4/8 | 8/8 |
| find-title | 65.54 | 266.86 | 55.93 | 1.10× | 4.92× | 8/8 | 8/8 |
| find-encoded | 36.44 | 107.90 | 33.93 | 1.06× | 3.20× | 8/8 | 8/8 |
| find-rare | 37.44 | 123.46 | 35.37 | 1.06× | 3.45× | 8/8 | 8/8 |
| find-common | 31.24 | 88.50 | 31.41 | 0.94× | 2.70× | 2/8 | 8/8 |
| find-pair | 55.41 | 187.55 | 43.69 | 1.09× | 4.51× | 6/8 | 8/8 |
| find-byte | 31.92 | 100.10 | 30.67 | 1.00× | 3.28× | 4/8 | 8/8 |
| find-url | 39.67 | 118.83 | 35.38 | 1.12× | 3.32× | 8/8 | 8/8 |
| search-short-abac | 2.29 | 5.68 | 2.33 | 0.99× | 2.41× | 3/8 | 8/8 |
| search-short-cba | 2.24 | 10.69 | 2.39 | 0.97× | 4.67× | 4/8 | 8/8 |
| search-labels-réussi | 4.78 | 14.35 | 4.67 | 1.03× | 3.16× | 4/8 | 8/8 |
| search-labels-просмотр | 4.55 | 10.35 | 4.26 | 1.07× | 2.49× | 6/8 | 8/8 |
| search-labels-penXing | 14.44 | 21.74 | 4.29 | 3.34× | 5.19× | 8/8 | 8/8 |
| search-short-abaaaaac | 6.30 | 13.43 | 2.53 | 2.49× | 5.30× | 8/8 | 8/8 |
| search-short-aca | 2.38 | 6.48 | 2.15 | 1.02× | 2.58× | 5/8 | 8/8 |
| search-alternating-bbb | 4.35 | 65.57 | 4.06 | 1.08× | 16.46× | 8/8 | 8/8 |
| search-alternating-abaaab | 53.53 | 64.66 | 4.16 | 13.00× | 15.76× | 8/8 | 8/8 |
| search-alternating-aaab | 5.83 | 74.90 | 5.17 | 1.08× | 15.18× | 7/8 | 8/8 |
| search-alternating-aaaaa | 5.47 | 75.55 | 4.87 | 1.11× | 16.24× | 6/8 | 8/8 |
| search-alternating-aaa | 4.48 | 65.05 | 4.26 | 1.06× | 15.32× | 8/8 | 8/8 |

[find46-hybrid-a](find46-hybrid-a.csv)

