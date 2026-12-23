### find-window versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 492.27 | 1422.00 | 433.27 | 1.11× | 3.28× | 12/16 | 16/16 |
| find-utf8 | 64.83 | 624.89 | 61.54 | 1.00× | 10.45× | 8/16 | 16/16 |
| find-title | 62.73 | 272.47 | 55.93 | 1.06× | 4.99× | 14/16 | 16/16 |
| find-encoded | 36.20 | 105.64 | 34.20 | 1.06× | 3.10× | 15/16 | 16/16 |
| find-rare | 39.07 | 126.41 | 35.59 | 1.06× | 3.49× | 13/16 | 16/16 |
| find-common | 31.39 | 91.54 | 32.31 | 0.95× | 2.75× | 4/16 | 16/16 |
| find-pair | 42.21 | 187.97 | 40.52 | 1.06× | 4.73× | 11/16 | 16/16 |
| find-byte | 32.00 | 99.23 | 31.16 | 0.97× | 3.14× | 6/16 | 16/16 |
| find-url | 42.82 | 134.03 | 38.84 | 1.11× | 3.32× | 13/16 | 16/16 |
| search-short-abac | 1.86 | 5.17 | 2.16 | 0.93× | 2.38× | 3/16 | 16/16 |
| search-short-cba | 2.30 | 11.42 | 2.44 | 0.94× | 4.55× | 6/16 | 16/16 |
| search-labels-réussi | 4.96 | 14.62 | 5.06 | 1.00× | 3.13× | 8/16 | 16/16 |
| search-labels-просмотр | 4.44 | 10.35 | 4.15 | 1.05× | 2.72× | 12/16 | 16/16 |
| search-labels-penXing | 14.22 | 21.87 | 4.29 | 3.32× | 5.13× | 16/16 | 16/16 |
| search-short-abaaaaac | 6.25 | 13.03 | 2.44 | 2.54× | 5.41× | 16/16 | 16/16 |
| search-short-aca | 1.82 | 5.68 | 2.02 | 0.94× | 2.55× | 5/16 | 16/16 |
| search-alternating-bbb | 4.40 | 65.09 | 4.20 | 1.08× | 15.69× | 14/16 | 16/16 |
| search-alternating-abaaab | 52.87 | 63.68 | 4.17 | 12.89× | 15.47× | 16/16 | 16/16 |
| search-alternating-aaab | 4.79 | 66.70 | 4.49 | 1.07× | 15.13× | 11/16 | 16/16 |
| search-alternating-aaaaa | 4.92 | 73.00 | 4.48 | 1.09× | 16.26× | 12/16 | 16/16 |
| search-alternating-aaa | 4.83 | 69.75 | 4.33 | 1.06× | 15.58× | 14/16 | 16/16 |

[find46-hybrid-a](find46-hybrid-a.csv) · [find46-hybrid-b](find46-hybrid-b.csv)

