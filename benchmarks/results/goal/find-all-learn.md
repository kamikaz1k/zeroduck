### find-all versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-aaa | 4.39 | 66.94 | 52.93 | 0.08× | 1.25× | 0/8 | 8/8 |
| search-alternating-aaaaa | 4.35 | 63.98 | 51.88 | 0.08× | 1.22× | 0/8 | 8/8 |
| search-alternating-aaab | 4.34 | 64.18 | 51.82 | 0.08× | 1.24× | 0/8 | 8/8 |
| search-alternating-abaaab | 53.01 | 70.32 | 54.92 | 0.98× | 1.18× | 2/8 | 6/8 |
| search-alternating-bbb | 4.35 | 64.24 | 52.74 | 0.08× | 1.23× | 0/8 | 8/8 |
| search-short-aca | 1.75 | 4.88 | 2.27 | 0.77× | 2.16× | 0/8 | 8/8 |
| search-short-abaaaaac | 6.27 | 12.86 | 5.88 | 1.07× | 2.17× | 8/8 | 8/8 |
| search-labels-penXing | 10.09 | 20.18 | 9.82 | 1.03× | 2.03× | 7/8 | 8/8 |
| search-labels-peNdXng | 10.05 | 17.68 | 9.70 | 1.04× | 1.82× | 7/8 | 8/8 |
| search-labels-ndind | 9.92 | 26.16 | 3.54 | 2.82× | 7.38× | 8/8 | 8/8 |
| search-alternating-abababa | 3.28 | 9.23 | 3.40 | 0.96× | 2.72× | 1/8 | 8/8 |
| search-alternating-ababab | 3.29 | 9.58 | 3.36 | 0.98× | 2.87× | 2/8 | 8/8 |
| search-labels-dang | 3.45 | 21.16 | 9.66 | 0.36× | 2.19× | 0/8 | 8/8 |
| search-alternating-abac | 52.61 | 65.58 | 4.08 | 12.93× | 16.03× | 8/8 | 8/8 |
| search-alternating-abababac | 53.82 | 64.45 | 4.06 | 13.27× | 15.88× | 8/8 | 8/8 |
| search-alternating-baa | 52.31 | 65.03 | 3.99 | 13.04× | 16.21× | 8/8 | 8/8 |
| search-alternating-aac | 4.58 | 73.66 | 3.98 | 1.14× | 16.49× | 6/8 | 8/8 |
| search-labels-pending | 4.78 | 13.10 | 4.35 | 1.10× | 2.93× | 5/8 | 8/8 |
| search-labels-state | 3.94 | 12.35 | 3.58 | 1.12× | 3.44× | 8/8 | 8/8 |
| search-labels-done | 3.60 | 20.78 | 3.54 | 1.01× | 5.61× | 4/8 | 8/8 |
| search-labels-あい | 3.63 | 10.07 | 3.44 | 1.06× | 2.90× | 5/8 | 8/8 |
| search-labels-просмотр | 4.40 | 10.52 | 4.17 | 1.09× | 2.61× | 6/8 | 8/8 |
| search-labels-réussi | 3.67 | 11.57 | 3.76 | 0.98× | 3.14× | 3/8 | 8/8 |
| search-short-cba | 2.06 | 9.72 | 2.09 | 0.98× | 4.61× | 3/8 | 8/8 |
| search-short-abac | 1.72 | 4.72 | 1.98 | 0.87× | 2.35× | 0/8 | 8/8 |
| find-url | 38.91 | 116.67 | 33.49 | 1.16× | 3.44× | 8/8 | 8/8 |
| find-byte | 28.38 | 87.11 | 28.77 | 0.98× | 2.99× | 1/8 | 8/8 |
| find-pair | 35.99 | 155.36 | 34.11 | 1.05× | 4.56× | 6/8 | 8/8 |
| find-common | 29.67 | 84.21 | 30.12 | 0.97× | 2.78× | 2/8 | 8/8 |
| find-rare | 37.14 | 123.67 | 35.41 | 1.05× | 3.45× | 6/8 | 8/8 |
| find-encoded | 35.46 | 102.34 | 32.01 | 1.11× | 3.19× | 7/8 | 8/8 |
| find-title | 54.75 | 289.60 | 54.30 | 1.03× | 4.88× | 5/8 | 8/8 |
| find-utf8 | 60.07 | 598.12 | 73.20 | 0.84× | 8.53× | 1/8 | 8/8 |
| Q21 URL contains | 442.58 | 1302.40 | 414.34 | 0.94× | 2.97× | 3/8 | 8/8 |

[mismatch46](mismatch46.csv)

