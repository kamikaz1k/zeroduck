### cover-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-long | 15.75 | 17.20 | 15.79 | 1.01× | 1.07× | 3/5 | 4/5 |
| short-collisions-exact | 2.71 | 2.92 | 2.66 | 1.02× | 1.10× | 3/5 | 3/5 |
| short-variable-group | 4.69 | 4.96 | 5.36 | 0.97× | 1.04× | 2/5 | 3/5 |
| short-be16-group | 7.01 | 5.36 | 6.70 | 0.90× | 0.81× | 2/5 | 1/5 |
| short-be7-group | 2.60 | 4.33 | 2.75 | 0.95× | 1.55× | 1/5 | 5/5 |
| short-be3-group | 3.60 | 6.05 | 3.57 | 1.12× | 1.75× | 3/5 | 5/5 |
| exact-Referer-8 | 144.86 | 161.51 | 109.78 | 1.32× | 1.44× | 3/5 | 4/5 |
| exact-URL-8 | 120.96 | 181.62 | 113.85 | 1.00× | 1.33× | 2/5 | 5/5 |
| exact-Title-8 | 129.54 | 229.27 | 155.21 | 0.83× | 1.36× | 0/5 | 4/5 |
| many-dense-SNAPPY-group | 88.92 | 60.86 | 76.63 | 1.13× | 0.69× | 5/5 | 0/5 |
| self-many-exact | 27.43 | 36.51 | 28.93 | 0.94× | 1.29× | 1/5 | 5/5 |
| self-hot-group | 13.04 | 19.56 | 13.30 | 0.99× | 1.45× | 2/5 | 5/5 |
| self-many-group | 47.37 | 41.15 | 45.33 | 0.98× | 0.92× | 2/5 | 1/5 |
| self-spread-group | 15.87 | 22.02 | 16.32 | 0.95× | 1.35× | 2/5 | 4/5 |
| report-Q15-8 | 54.08 | 66.27 | 55.62 | 0.99× | 1.16× | 2/5 | 4/5 |
| report-Q14-8 | 48.70 | 71.29 | 47.65 | 1.02× | 1.46× | 3/5 | 5/5 |
| top8 | 34.74 | 44.90 | 37.98 | 0.98× | 1.28× | 2/5 | 5/5 |
| phrases8 | 36.53 | 52.10 | 36.80 | 0.98× | 1.48× | 2/5 | 5/5 |
| Q38 Title ranking | 12.76 | 35.00 | 12.63 | 1.00× | 2.77× | 4/5 | 5/5 |
| Q37 URL ranking | 40.12 | 69.31 | 41.68 | 1.11× | 2.13× | 3/5 | 5/5 |
| report-Q15-100 | 457.75 | 822.89 | 462.68 | 0.99× | 1.81× | 2/5 | 5/5 |
| report-Q14-100 | 450.01 | 1019.64 | 435.53 | 1.01× | 2.53× | 3/5 | 5/5 |
| Q13 phrase ranking | 296.12 | 462.28 | 294.57 | 1.01× | 1.52× | 3/5 | 5/5 |
| Q6 distinct phrases | 253.90 | 386.25 | 245.56 | 1.03× | 1.63× | 3/5 | 4/5 |

[cover47-b](cover47-b.csv)

