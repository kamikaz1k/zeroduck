### slot-select versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 54.74 | 64.06 | 56.48 | 0.96× | 1.10× | 1/6 | 5/6 |
| report-Q14-8 | 53.18 | 79.10 | 53.33 | 0.96× | 1.46× | 2/6 | 6/6 |
| report-Q11-100 | 63.29 | 116.16 | 63.13 | 1.03× | 1.85× | 4/6 | 6/6 |
| top8 | 34.53 | 38.90 | 34.53 | 1.01× | 1.11× | 3/6 | 6/6 |
| phrases8 | 30.70 | 34.86 | 30.87 | 0.99× | 1.12× | 1/6 | 6/6 |
| exact-Referer-8 | 185.27 | 160.10 | 148.62 | 1.10× | 1.02× | 3/6 | 3/6 |
| exact-Title-8 | 134.95 | 162.06 | 133.43 | 1.02× | 1.25× | 3/6 | 6/6 |
| exact-URL-8 | 121.08 | 143.72 | 122.86 | 0.99× | 1.19× | 3/6 | 6/6 |
| self-spread-group | 13.01 | 19.15 | 13.12 | 0.99× | 1.47× | 2/6 | 6/6 |
| self-many-group | 52.43 | 52.74 | 49.96 | 1.03× | 1.02× | 4/6 | 3/6 |
| self-many-exact | 32.18 | 34.91 | 30.42 | 1.04× | 1.12× | 3/6 | 6/6 |
| self-hot-group | 14.02 | 19.72 | 13.92 | 0.99× | 1.37× | 2/6 | 5/6 |
| self-dict-group | 3.50 | 5.69 | 3.85 | 0.93× | 1.38× | 1/6 | 6/6 |
| self-dict-exact | 2.09 | 4.73 | 2.04 | 1.04× | 2.33× | 4/6 | 6/6 |
| distinct-hot | 9.52 | 18.00 | 9.61 | 0.99× | 1.95× | 3/6 | 6/6 |
| distinct-one | 25.74 | 27.68 | 24.55 | 1.03× | 1.13× | 4/6 | 5/6 |
| composite-hot | 5.62 | 7.48 | 6.18 | 1.00× | 1.24× | 3/6 | 6/6 |
| composite-sparse | 6.43 | 5.86 | 5.85 | 1.08× | 1.00× | 6/6 | 3/6 |
| composite-wide | 28.90 | 18.16 | 31.01 | 0.94× | 0.58× | 2/6 | 1/6 |
| composite-one | 20.01 | 18.01 | 20.63 | 0.97× | 0.86× | 2/6 | 0/6 |
| report-Q15-100 | 451.25 | 581.59 | 461.31 | 1.05× | 1.29× | 4/6 | 6/6 |
| report-Q14-100 | 453.85 | 938.62 | 491.55 | 1.00× | 1.87× | 3/6 | 6/6 |
| Q13 phrase ranking | 284.41 | 452.58 | 279.61 | 1.05× | 1.54× | 4/6 | 6/6 |
| Q6 distinct phrases | 256.61 | 386.94 | 254.68 | 1.01× | 1.47× | 4/6 | 6/6 |

[key-hints46](key-hints46.csv)

