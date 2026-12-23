### find-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 413.47 | 1363.01 | 430.53 | 1.00× | 3.09× | 4/8 | 8/8 |
| find-utf8 | 56.90 | 568.61 | 58.35 | 1.03× | 9.88× | 5/8 | 8/8 |
| find-title | 75.12 | 292.67 | 60.32 | 1.26× | 5.09× | 6/8 | 8/8 |
| find-encoded | 38.70 | 111.17 | 33.49 | 1.13× | 3.32× | 8/8 | 8/8 |
| find-rare | 43.34 | 140.82 | 38.82 | 1.11× | 3.88× | 6/8 | 8/8 |
| find-common | 30.91 | 95.20 | 32.00 | 0.96× | 2.99× | 3/8 | 8/8 |
| find-pair | 36.11 | 158.35 | 33.22 | 1.10× | 4.66× | 8/8 | 8/8 |
| find-byte | 30.60 | 90.19 | 29.42 | 1.04× | 3.06× | 5/8 | 8/8 |
| find-url | 41.73 | 116.95 | 33.94 | 1.20× | 3.44× | 8/8 | 8/8 |
| search-short-abac | 1.70 | 4.51 | 1.94 | 0.88× | 2.31× | 0/8 | 8/8 |
| search-short-cba | 2.08 | 10.88 | 2.24 | 0.98× | 4.74× | 2/8 | 8/8 |
| search-labels-réussi | 4.35 | 11.49 | 4.09 | 1.05× | 2.95× | 5/8 | 8/8 |
| search-labels-просмотр | 3.60 | 10.59 | 3.48 | 1.06× | 3.01× | 8/8 | 8/8 |
| search-labels-あい | 6.13 | 22.81 | 6.69 | 0.98× | 2.42× | 4/8 | 7/8 |
| search-labels-done | 4.06 | 21.84 | 4.08 | 1.01× | 4.88× | 5/8 | 8/8 |
| search-labels-state | 4.58 | 12.43 | 4.04 | 1.09× | 3.21× | 7/8 | 8/8 |
| search-labels-pending | 3.50 | 10.94 | 3.29 | 1.05× | 3.35× | 6/8 | 8/8 |
| search-alternating-aac | 5.48 | 82.46 | 4.32 | 1.11× | 17.15× | 7/8 | 8/8 |
| search-alternating-baa | 53.20 | 68.10 | 4.25 | 12.34× | 16.00× | 8/8 | 8/8 |
| search-alternating-abababac | 66.18 | 70.76 | 4.33 | 14.22× | 15.18× | 8/8 | 8/8 |
| search-alternating-abac | 52.92 | 65.38 | 4.15 | 12.73× | 15.90× | 8/8 | 8/8 |
| search-labels-dang | 3.99 | 22.29 | 3.39 | 1.17× | 6.56× | 7/8 | 8/8 |
| search-alternating-ababab | 3.47 | 10.33 | 3.66 | 0.94× | 2.66× | 2/8 | 8/8 |
| search-alternating-abababa | 3.38 | 9.98 | 3.43 | 0.99× | 2.93× | 2/8 | 8/8 |
| search-labels-ndind | 10.04 | 27.86 | 3.75 | 2.65× | 7.05× | 8/8 | 8/8 |
| search-labels-peNdXng | 10.13 | 19.46 | 3.28 | 3.09× | 5.87× | 8/8 | 8/8 |
| search-labels-penXing | 10.23 | 20.34 | 3.35 | 3.05× | 6.00× | 8/8 | 8/8 |
| search-short-abaaaaac | 6.12 | 12.41 | 2.32 | 2.62× | 5.29× | 8/8 | 8/8 |
| search-short-aca | 1.76 | 4.73 | 2.02 | 0.88× | 2.37× | 0/8 | 8/8 |
| search-alternating-bbb | 4.41 | 65.37 | 4.22 | 1.06× | 15.42× | 6/8 | 8/8 |
| search-alternating-abaaab | 53.44 | 65.25 | 4.10 | 13.14× | 15.69× | 8/8 | 8/8 |
| search-alternating-aaab | 4.56 | 67.94 | 4.35 | 1.09× | 16.00× | 7/8 | 8/8 |
| search-alternating-aaaaa | 4.53 | 64.61 | 4.11 | 1.12× | 15.93× | 8/8 | 8/8 |
| search-alternating-aaa | 4.41 | 65.56 | 4.05 | 1.09× | 16.00× | 8/8 | 8/8 |

[steps46](steps46.csv)

