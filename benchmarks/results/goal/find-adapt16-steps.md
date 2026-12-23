### find-adapt16 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 413.47 | 1363.01 | 460.55 | 0.90× | 2.56× | 3/8 | 8/8 |
| find-utf8 | 56.90 | 568.61 | 61.41 | 0.97× | 9.23× | 1/8 | 8/8 |
| find-title | 75.12 | 292.67 | 58.93 | 1.22× | 4.79× | 5/8 | 8/8 |
| find-encoded | 38.70 | 111.17 | 38.94 | 1.01× | 2.89× | 4/8 | 8/8 |
| find-rare | 43.34 | 140.82 | 42.28 | 1.00× | 3.45× | 4/8 | 8/8 |
| find-common | 30.91 | 95.20 | 30.99 | 0.99× | 2.98× | 4/8 | 8/8 |
| find-pair | 36.11 | 158.35 | 40.31 | 1.00× | 4.19× | 3/8 | 8/8 |
| find-byte | 30.60 | 90.19 | 29.73 | 1.01× | 2.98× | 4/8 | 8/8 |
| find-url | 41.73 | 116.95 | 39.66 | 1.04× | 3.01× | 6/8 | 8/8 |
| search-short-abac | 1.70 | 4.51 | 1.76 | 0.97× | 2.55× | 3/8 | 8/8 |
| search-short-cba | 2.08 | 10.88 | 2.31 | 0.96× | 4.72× | 3/8 | 8/8 |
| search-labels-réussi | 4.35 | 11.49 | 4.51 | 0.97× | 2.67× | 0/8 | 8/8 |
| search-labels-просмотр | 3.60 | 10.59 | 3.76 | 0.95× | 2.68× | 2/8 | 8/8 |
| search-labels-あい | 6.13 | 22.81 | 6.47 | 0.89× | 2.99× | 3/8 | 8/8 |
| search-labels-done | 4.06 | 21.84 | 3.97 | 0.97× | 4.93× | 3/8 | 8/8 |
| search-labels-state | 4.58 | 12.43 | 4.21 | 1.08× | 3.14× | 7/8 | 8/8 |
| search-labels-pending | 3.50 | 10.94 | 3.21 | 1.09× | 3.40× | 7/8 | 8/8 |
| search-alternating-aac | 5.48 | 82.46 | 5.64 | 1.00× | 14.54× | 4/8 | 8/8 |
| search-alternating-baa | 53.20 | 68.10 | 4.88 | 11.16× | 14.18× | 8/8 | 8/8 |
| search-alternating-abababac | 66.18 | 70.76 | 5.52 | 11.74× | 12.83× | 8/8 | 8/8 |
| search-alternating-abac | 52.92 | 65.38 | 4.62 | 11.52× | 14.31× | 8/8 | 8/8 |
| search-labels-dang | 3.99 | 22.29 | 4.14 | 1.00× | 5.30× | 4/8 | 8/8 |
| search-alternating-ababab | 3.47 | 10.33 | 3.75 | 0.94× | 2.76× | 1/8 | 8/8 |
| search-alternating-abababa | 3.38 | 9.98 | 3.44 | 0.99× | 2.85× | 1/8 | 8/8 |
| search-labels-ndind | 10.04 | 27.86 | 4.10 | 2.47× | 6.35× | 8/8 | 8/8 |
| search-labels-peNdXng | 10.13 | 19.46 | 3.58 | 2.84× | 5.42× | 8/8 | 8/8 |
| search-labels-penXing | 10.23 | 20.34 | 3.69 | 2.82× | 5.47× | 8/8 | 8/8 |
| search-short-abaaaaac | 6.12 | 12.41 | 2.35 | 2.63× | 5.32× | 8/8 | 8/8 |
| search-short-aca | 1.76 | 4.73 | 1.83 | 0.98× | 2.61× | 3/8 | 8/8 |
| search-alternating-bbb | 4.41 | 65.37 | 4.60 | 0.96× | 14.10× | 2/8 | 8/8 |
| search-alternating-abaaab | 53.44 | 65.25 | 4.80 | 11.32× | 13.52× | 8/8 | 8/8 |
| search-alternating-aaab | 4.56 | 67.94 | 4.94 | 0.95× | 14.24× | 2/8 | 8/8 |
| search-alternating-aaaaa | 4.53 | 64.61 | 4.64 | 0.97× | 13.96× | 1/8 | 8/8 |
| search-alternating-aaa | 4.41 | 65.56 | 4.60 | 0.96× | 14.05× | 1/8 | 8/8 |

[steps46](steps46.csv)

