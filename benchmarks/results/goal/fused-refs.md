### pair-refs versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 30.60 | 25.40 | 27.50 | 1.11× | 0.80× | 5/8 | 2/8 |
| composite-wide | 34.14 | 19.58 | 35.89 | 0.96× | 0.54× | 3/8 | 0/8 |
| composite-hot | 5.53 | 8.02 | 6.14 | 0.95× | 1.35× | 2/8 | 8/8 |
| composite-sparse | 7.55 | 6.78 | 7.51 | 0.99× | 0.89× | 4/8 | 3/8 |
| report-Q11-8 | 12.30 | 13.91 | 12.47 | 1.01× | 1.14× | 5/8 | 7/8 |
| report-Q14-8 | 71.26 | 100.10 | 60.83 | 1.11× | 1.48× | 8/8 | 7/8 |
| report-Q15-8 | 74.86 | 77.26 | 63.30 | 1.07× | 1.05× | 6/8 | 4/8 |
| phrases8 | 32.33 | 38.02 | 33.44 | 0.98× | 1.12× | 1/8 | 8/8 |
| top8 | 39.23 | 42.05 | 38.86 | 1.00× | 1.09× | 4/8 | 5/8 |
| self-many-exact | 35.62 | 37.18 | 36.82 | 0.98× | 1.02× | 0/8 | 6/8 |
| self-many-group | 51.01 | 45.06 | 53.53 | 0.96× | 0.82× | 1/8 | 0/8 |
| exact-URL-8 | 130.21 | 152.08 | 139.09 | 0.96× | 1.09× | 2/8 | 5/8 |
| exact-Title-8 | 141.48 | 172.98 | 133.82 | 1.03× | 1.31× | 5/8 | 8/8 |
| exact-Referer-8 | 151.78 | 175.22 | 147.09 | 1.08× | 1.16× | 5/8 | 7/8 |
| report-Q11-100 | 89.15 | 117.85 | 87.68 | 1.01× | 1.31× | 5/8 | 8/8 |
| report-Q14-100 | 565.20 | 841.64 | 579.93 | 0.98× | 1.54× | 4/8 | 8/8 |
| report-Q15-100 | 548.36 | 672.23 | 529.73 | 1.03× | 1.34× | 4/8 | 7/8 |
| Q6 distinct phrases | 278.07 | 452.66 | 290.17 | 0.95× | 1.46× | 3/8 | 7/8 |
| Q13 phrase ranking | 330.34 | 429.78 | 326.70 | 1.00× | 1.27× | 4/8 | 8/8 |

[direct-refs](direct-refs.csv)

