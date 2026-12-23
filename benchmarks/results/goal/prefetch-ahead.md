### prefetch-ahead versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 54.74 | 64.06 | 61.95 | 0.95× | 1.08× | 2/6 | 4/6 |
| report-Q14-8 | 53.18 | 79.10 | 52.73 | 0.95× | 1.45× | 1/6 | 6/6 |
| report-Q11-100 | 63.29 | 116.16 | 61.61 | 1.03× | 1.88× | 3/6 | 6/6 |
| top8 | 34.53 | 38.90 | 34.50 | 1.00× | 1.11× | 3/6 | 5/6 |
| phrases8 | 30.70 | 34.86 | 30.21 | 1.01× | 1.15× | 4/6 | 6/6 |
| exact-Referer-8 | 185.27 | 160.10 | 154.76 | 1.07× | 0.94× | 3/6 | 3/6 |
| exact-Title-8 | 134.95 | 162.06 | 125.56 | 1.06× | 1.27× | 3/6 | 5/6 |
| exact-URL-8 | 121.08 | 143.72 | 127.34 | 0.96× | 1.10× | 2/6 | 5/6 |
| self-spread-group | 13.01 | 19.15 | 14.17 | 0.93× | 1.37× | 1/6 | 6/6 |
| self-many-group | 52.43 | 52.74 | 47.05 | 1.08× | 1.03× | 5/6 | 3/6 |
| self-many-exact | 32.18 | 34.91 | 29.85 | 1.02× | 1.17× | 5/6 | 5/6 |
| self-hot-group | 14.02 | 19.72 | 14.62 | 0.93× | 1.28× | 1/6 | 5/6 |
| self-dict-group | 3.50 | 5.69 | 3.51 | 1.01× | 1.62× | 3/6 | 6/6 |
| self-dict-exact | 2.09 | 4.73 | 1.97 | 1.07× | 2.43× | 4/6 | 6/6 |
| distinct-hot | 9.52 | 18.00 | 9.25 | 1.03× | 1.96× | 4/6 | 6/6 |
| distinct-one | 25.74 | 27.68 | 23.42 | 1.07× | 1.19× | 4/6 | 5/6 |
| composite-hot | 5.62 | 7.48 | 6.48 | 0.98× | 1.16× | 2/6 | 6/6 |
| composite-sparse | 6.43 | 5.86 | 5.76 | 1.10× | 0.99× | 6/6 | 3/6 |
| composite-wide | 28.90 | 18.16 | 32.47 | 0.89× | 0.56× | 2/6 | 0/6 |
| composite-one | 20.01 | 18.01 | 22.01 | 0.93× | 0.82× | 1/6 | 0/6 |
| report-Q15-100 | 451.25 | 581.59 | 422.41 | 1.04× | 1.32× | 5/6 | 6/6 |
| report-Q14-100 | 453.85 | 938.62 | 486.96 | 0.91× | 1.80× | 2/6 | 6/6 |
| Q13 phrase ranking | 284.41 | 452.58 | 287.50 | 0.99× | 1.58× | 3/6 | 6/6 |
| Q6 distinct phrases | 256.61 | 386.94 | 256.78 | 0.99× | 1.44× | 3/6 | 6/6 |

[key-hints46](key-hints46.csv)

