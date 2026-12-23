### cover-match versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-long | 15.75 | 17.20 | 16.71 | 0.94× | 1.12× | 0/5 | 3/5 |
| short-collisions-exact | 2.71 | 2.92 | 2.67 | 0.96× | 0.99× | 2/5 | 2/5 |
| short-variable-group | 4.69 | 4.96 | 5.03 | 0.95× | 1.01× | 1/5 | 3/5 |
| short-be16-group | 7.01 | 5.36 | 7.18 | 0.92× | 0.83× | 2/5 | 0/5 |
| short-be7-group | 2.60 | 4.33 | 2.95 | 0.90× | 1.57× | 0/5 | 5/5 |
| short-be3-group | 3.60 | 6.05 | 3.48 | 1.00× | 1.87× | 2/5 | 5/5 |
| exact-Referer-8 | 144.86 | 161.51 | 129.47 | 1.00× | 1.25× | 3/5 | 4/5 |
| exact-URL-8 | 120.96 | 181.62 | 132.40 | 1.00× | 1.38× | 2/5 | 4/5 |
| exact-Title-8 | 129.54 | 229.27 | 121.68 | 1.05× | 1.61× | 3/5 | 5/5 |
| many-dense-SNAPPY-group | 88.92 | 60.86 | 76.77 | 1.16× | 0.76× | 5/5 | 0/5 |
| self-many-exact | 27.43 | 36.51 | 27.70 | 0.99× | 1.33× | 1/5 | 5/5 |
| self-hot-group | 13.04 | 19.56 | 13.23 | 0.98× | 1.46× | 1/5 | 5/5 |
| self-many-group | 47.37 | 41.15 | 45.87 | 1.00× | 0.90× | 3/5 | 2/5 |
| self-spread-group | 15.87 | 22.02 | 17.38 | 0.90× | 1.27× | 2/5 | 5/5 |
| report-Q15-8 | 54.08 | 66.27 | 55.48 | 0.98× | 1.16× | 2/5 | 4/5 |
| report-Q14-8 | 48.70 | 71.29 | 48.48 | 1.02× | 1.45× | 3/5 | 5/5 |
| top8 | 34.74 | 44.90 | 36.84 | 0.95× | 1.26× | 2/5 | 5/5 |
| phrases8 | 36.53 | 52.10 | 32.52 | 0.99× | 1.62× | 2/5 | 5/5 |
| Q38 Title ranking | 12.76 | 35.00 | 13.24 | 0.98× | 2.66× | 2/5 | 5/5 |
| Q37 URL ranking | 40.12 | 69.31 | 38.11 | 1.04× | 1.82× | 3/5 | 5/5 |
| report-Q15-100 | 457.75 | 822.89 | 418.72 | 1.14× | 1.73× | 4/5 | 5/5 |
| report-Q14-100 | 450.01 | 1019.64 | 414.51 | 1.07× | 2.59× | 3/5 | 5/5 |
| Q13 phrase ranking | 296.12 | 462.28 | 251.12 | 1.15× | 1.69× | 3/5 | 5/5 |
| Q6 distinct phrases | 253.90 | 386.25 | 288.58 | 0.92× | 1.44× | 1/5 | 5/5 |

[cover47-b](cover47-b.csv)

