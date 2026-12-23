### v43 versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| common-plain-first-2 | 9.79 | 4.73 | 3.43 | 2.69× | 1.40× | 6/6 | 5/6 |
| common-plain-last-4 | 3.11 | 6.09 | 3.23 | 1.00× | 1.85× | 3/6 | 6/6 |
| common-plain-first-64 | 3.09 | 4.85 | 2.64 | 1.18× | 1.84× | 6/6 | 6/6 |
| common-plain-last-64 | 5.24 | 6.35 | 3.13 | 1.64× | 2.14× | 6/6 | 6/6 |
| common-plain-dense-64 | 30.38 | 5.48 | 3.14 | 9.81× | 1.71× | 6/6 | 5/6 |
| common-plain-dense-256 | 406.52 | 9.29 | 3.79 | 112.67× | 2.32× | 6/6 | 6/6 |
| common-dict-first-2 | 0.94 | 2.34 | 0.87 | 1.10× | 2.61× | 5/6 | 6/6 |
| common-dict-last-4 | 1.01 | 2.62 | 1.01 | 1.00× | 2.67× | 3/6 | 6/6 |
| common-dict-first-64 | 1.97 | 6.45 | 2.31 | 0.96× | 2.89× | 3/6 | 6/6 |
| common-dict-last-64 | 1.50 | 5.44 | 1.64 | 0.88× | 2.76× | 2/6 | 6/6 |
| common-dict-dense-64 | 1.11 | 3.15 | 1.03 | 1.12× | 3.05× | 5/6 | 6/6 |
| common-dict-dense-256 | 5.58 | 4.92 | 1.34 | 4.32× | 3.75× | 6/6 | 6/6 |
| members-models-8 | 1.12 | 7.99 | 1.18 | 0.97× | 6.93× | 2/6 | 6/6 |
| members-2-8 | 24.11 | 37.53 | 15.50 | 1.57× | 2.41× | 6/6 | 6/6 |
| members-8-8 | 18.28 | 37.97 | 14.54 | 1.26× | 2.63× | 6/6 | 6/6 |
| members-64-8 | 18.58 | 45.72 | 15.16 | 1.23× | 3.02× | 6/6 | 6/6 |
| members-512-8 | 26.42 | 41.62 | 15.35 | 1.73× | 2.71× | 6/6 | 6/6 |
| members-4096-8 | 614.11 | 67.36 | 17.19 | 35.00× | 3.91× | 6/6 | 6/6 |
| members-models-100 | 5.78 | 59.35 | 6.13 | 0.94× | 9.61× | 2/6 | 6/6 |
| members-2-100 | 169.10 | 291.13 | 111.98 | 1.49× | 2.48× | 6/6 | 6/6 |
| members-8-100 | 128.61 | 332.51 | 113.04 | 1.13× | 2.97× | 5/6 | 6/6 |
| members-64-100 | 148.17 | 392.37 | 123.12 | 1.17× | 3.08× | 5/6 | 6/6 |
| members-512-100 | 195.87 | 344.81 | 124.05 | 1.62× | 2.82× | 6/6 | 6/6 |
| members-4096-100 | 5385.38 | 484.18 | 135.66 | 40.04× | 3.62× | 6/6 | 6/6 |

[v43-members](v43-members.csv)

