### prefetch-records versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 54.74 | 64.06 | 66.17 | 0.92× | 1.00× | 1/6 | 3/6 |
| report-Q14-8 | 53.18 | 79.10 | 53.01 | 1.00× | 1.46× | 3/6 | 6/6 |
| report-Q11-100 | 63.29 | 116.16 | 61.06 | 1.04× | 1.91× | 4/6 | 5/6 |
| top8 | 34.53 | 38.90 | 34.61 | 1.00× | 1.11× | 3/6 | 5/6 |
| phrases8 | 30.70 | 34.86 | 30.77 | 1.00× | 1.13× | 3/6 | 6/6 |
| exact-Referer-8 | 185.27 | 160.10 | 140.09 | 1.20× | 1.09× | 3/6 | 4/6 |
| exact-Title-8 | 134.95 | 162.06 | 125.89 | 1.06× | 1.27× | 4/6 | 6/6 |
| exact-URL-8 | 121.08 | 143.72 | 128.71 | 0.97× | 1.10× | 1/6 | 5/6 |
| self-spread-group | 13.01 | 19.15 | 12.52 | 1.02× | 1.51× | 5/6 | 6/6 |
| self-many-group | 52.43 | 52.74 | 43.42 | 1.15× | 1.00× | 4/6 | 3/6 |
| self-many-exact | 32.18 | 34.91 | 28.46 | 1.08× | 1.19× | 6/6 | 6/6 |
| self-hot-group | 14.02 | 19.72 | 14.20 | 1.00× | 1.31× | 3/6 | 6/6 |
| self-dict-group | 3.50 | 5.69 | 3.69 | 0.98× | 1.47× | 2/6 | 6/6 |
| self-dict-exact | 2.09 | 4.73 | 1.95 | 1.02× | 2.38× | 3/6 | 6/6 |
| distinct-hot | 9.52 | 18.00 | 9.32 | 1.01× | 1.94× | 3/6 | 6/6 |
| distinct-one | 25.74 | 27.68 | 22.75 | 1.10× | 1.20× | 4/6 | 5/6 |
| composite-hot | 5.62 | 7.48 | 6.01 | 0.99× | 1.32× | 3/6 | 6/6 |
| composite-sparse | 6.43 | 5.86 | 6.30 | 1.05× | 0.96× | 4/6 | 1/6 |
| composite-wide | 28.90 | 18.16 | 29.21 | 1.01× | 0.67× | 3/6 | 0/6 |
| composite-one | 20.01 | 18.01 | 19.47 | 1.02× | 0.92× | 4/6 | 0/6 |
| report-Q15-100 | 451.25 | 581.59 | 439.75 | 0.98× | 1.23× | 2/6 | 6/6 |
| report-Q14-100 | 453.85 | 938.62 | 453.24 | 0.96× | 1.97× | 2/6 | 5/6 |
| Q13 phrase ranking | 284.41 | 452.58 | 309.63 | 0.95× | 1.40× | 2/6 | 6/6 |
| Q6 distinct phrases | 256.61 | 386.94 | 271.02 | 0.93× | 1.38× | 2/6 | 6/6 |

[key-hints46](key-hints46.csv)

