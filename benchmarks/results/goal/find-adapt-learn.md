### find-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| search-alternating-aaa | 4.39 | 66.94 | 4.27 | 1.06× | 15.49× | 7/8 | 8/8 |
| search-alternating-aaaaa | 4.35 | 63.98 | 4.10 | 1.06× | 15.51× | 7/8 | 8/8 |
| search-alternating-aaab | 4.34 | 64.18 | 4.14 | 1.05× | 15.47× | 6/8 | 8/8 |
| search-alternating-abaaab | 53.01 | 70.32 | 4.14 | 12.89× | 15.99× | 8/8 | 8/8 |
| search-alternating-bbb | 4.35 | 64.24 | 4.10 | 1.06× | 15.72× | 7/8 | 8/8 |
| search-short-aca | 1.75 | 4.88 | 2.04 | 0.87× | 2.38× | 0/8 | 8/8 |
| search-short-abaaaaac | 6.27 | 12.86 | 2.40 | 2.61× | 5.41× | 8/8 | 8/8 |
| search-labels-penXing | 10.09 | 20.18 | 3.30 | 3.05× | 6.08× | 8/8 | 8/8 |
| search-labels-peNdXng | 10.05 | 17.68 | 3.35 | 3.00× | 5.06× | 8/8 | 8/8 |
| search-labels-ndind | 9.92 | 26.16 | 3.77 | 2.61× | 6.73× | 8/8 | 8/8 |
| search-alternating-abababa | 3.28 | 9.23 | 3.46 | 0.95× | 2.57× | 1/8 | 8/8 |
| search-alternating-ababab | 3.29 | 9.58 | 3.45 | 0.94× | 2.70× | 2/8 | 8/8 |
| search-labels-dang | 3.45 | 21.16 | 3.34 | 1.03× | 6.30× | 5/8 | 8/8 |
| search-alternating-abac | 52.61 | 65.58 | 4.14 | 12.69× | 15.84× | 8/8 | 8/8 |
| search-alternating-abababac | 53.82 | 64.45 | 4.19 | 12.92× | 15.37× | 8/8 | 8/8 |
| search-alternating-baa | 52.31 | 65.03 | 4.08 | 12.98× | 16.00× | 8/8 | 8/8 |
| search-alternating-aac | 4.58 | 73.66 | 4.14 | 1.14× | 16.73× | 7/8 | 8/8 |
| search-labels-pending | 4.78 | 13.10 | 4.20 | 1.11× | 2.97× | 6/8 | 8/8 |
| search-labels-state | 3.94 | 12.35 | 3.60 | 1.11× | 3.39× | 8/8 | 8/8 |
| search-labels-done | 3.60 | 20.78 | 3.45 | 1.04× | 5.77× | 7/8 | 8/8 |
| search-labels-あい | 3.63 | 10.07 | 3.46 | 1.05× | 2.91× | 7/8 | 8/8 |
| search-labels-просмотр | 4.40 | 10.52 | 4.29 | 1.02× | 2.75× | 5/8 | 8/8 |
| search-labels-réussi | 3.67 | 11.57 | 3.68 | 1.02× | 3.12× | 5/8 | 8/8 |
| search-short-cba | 2.06 | 9.72 | 2.16 | 0.97× | 4.50× | 3/8 | 8/8 |
| search-short-abac | 1.72 | 4.72 | 2.01 | 0.86× | 2.39× | 0/8 | 8/8 |
| find-url | 38.91 | 116.67 | 32.94 | 1.18× | 3.45× | 8/8 | 8/8 |
| find-byte | 28.38 | 87.11 | 28.75 | 0.99× | 3.02× | 0/8 | 8/8 |
| find-pair | 35.99 | 155.36 | 33.10 | 1.08× | 4.58× | 6/8 | 8/8 |
| find-common | 29.67 | 84.21 | 30.05 | 0.97× | 2.77× | 2/8 | 8/8 |
| find-rare | 37.14 | 123.67 | 33.38 | 1.10× | 3.70× | 8/8 | 8/8 |
| find-encoded | 35.46 | 102.34 | 32.03 | 1.11× | 3.20× | 8/8 | 8/8 |
| find-title | 54.75 | 289.60 | 53.81 | 1.06× | 5.12× | 7/8 | 8/8 |
| find-utf8 | 60.07 | 598.12 | 55.30 | 1.03× | 10.49× | 5/8 | 8/8 |
| Q21 URL contains | 442.58 | 1302.40 | 442.00 | 1.14× | 3.31× | 6/8 | 8/8 |

[mismatch46](mismatch46.csv)

