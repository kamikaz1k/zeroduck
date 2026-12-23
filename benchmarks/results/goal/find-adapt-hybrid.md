### find-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 492.27 | 1422.00 | 382.25 | 1.14× | 3.31× | 12/16 | 15/16 |
| find-utf8 | 64.83 | 624.89 | 63.08 | 1.02× | 10.75× | 10/16 | 16/16 |
| find-title | 62.73 | 272.47 | 56.96 | 1.05× | 4.76× | 11/16 | 16/16 |
| find-encoded | 36.20 | 105.64 | 33.03 | 1.10× | 3.23× | 15/16 | 16/16 |
| find-rare | 39.07 | 126.41 | 34.61 | 1.12× | 3.59× | 14/16 | 16/16 |
| find-common | 31.39 | 91.54 | 32.19 | 0.97× | 2.78× | 6/16 | 16/16 |
| find-pair | 42.21 | 187.97 | 40.02 | 1.02× | 4.65× | 9/16 | 16/16 |
| find-byte | 32.00 | 99.23 | 32.05 | 0.98× | 3.05× | 7/16 | 16/16 |
| find-url | 42.82 | 134.03 | 37.38 | 1.14× | 3.36× | 13/16 | 16/16 |
| search-short-abac | 1.86 | 5.17 | 2.19 | 0.89× | 2.24× | 2/16 | 16/16 |
| search-short-cba | 2.30 | 11.42 | 2.34 | 1.00× | 4.78× | 8/16 | 16/16 |
| search-labels-réussi | 4.96 | 14.62 | 5.13 | 1.02× | 3.14× | 8/16 | 16/16 |
| search-labels-просмотр | 4.44 | 10.35 | 3.96 | 1.05× | 2.61× | 14/16 | 16/16 |
| search-labels-penXing | 14.22 | 21.87 | 4.07 | 3.42× | 5.44× | 16/16 | 16/16 |
| search-short-abaaaaac | 6.25 | 13.03 | 2.39 | 2.63× | 5.53× | 16/16 | 16/16 |
| search-short-aca | 1.82 | 5.68 | 2.06 | 0.90× | 2.51× | 3/16 | 16/16 |
| search-alternating-bbb | 4.40 | 65.09 | 4.19 | 1.08× | 15.69× | 13/16 | 16/16 |
| search-alternating-abaaab | 52.87 | 63.68 | 4.17 | 12.82× | 15.49× | 16/16 | 16/16 |
| search-alternating-aaab | 4.79 | 66.70 | 4.27 | 1.07× | 15.47× | 15/16 | 16/16 |
| search-alternating-aaaaa | 4.92 | 73.00 | 4.62 | 1.01× | 15.53× | 8/16 | 16/16 |
| search-alternating-aaa | 4.83 | 69.75 | 4.56 | 1.05× | 15.08× | 12/16 | 16/16 |

[find46-hybrid-a](find46-hybrid-a.csv) · [find46-hybrid-b](find46-hybrid-b.csv)

