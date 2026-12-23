### cover-copy versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-long | 15.75 | 17.20 | 15.88 | 0.95× | 1.09× | 2/5 | 3/5 |
| short-collisions-exact | 2.71 | 2.92 | 2.98 | 1.02× | 1.09× | 3/5 | 3/5 |
| short-variable-group | 4.69 | 4.96 | 4.89 | 1.00× | 1.01× | 2/5 | 3/5 |
| short-be16-group | 7.01 | 5.36 | 6.55 | 1.07× | 0.91× | 3/5 | 1/5 |
| short-be7-group | 2.60 | 4.33 | 2.86 | 0.98× | 1.55× | 2/5 | 5/5 |
| short-be3-group | 3.60 | 6.05 | 3.42 | 1.11× | 2.11× | 4/5 | 5/5 |
| exact-Referer-8 | 144.86 | 161.51 | 108.25 | 1.08× | 1.48× | 4/5 | 4/5 |
| exact-URL-8 | 120.96 | 181.62 | 105.13 | 1.18× | 1.47× | 4/5 | 5/5 |
| exact-Title-8 | 129.54 | 229.27 | 168.75 | 0.69× | 1.30× | 1/5 | 5/5 |
| many-dense-SNAPPY-group | 88.92 | 60.86 | 76.71 | 1.25× | 0.78× | 5/5 | 0/5 |
| self-many-exact | 27.43 | 36.51 | 27.32 | 1.01× | 1.38× | 4/5 | 4/5 |
| self-hot-group | 13.04 | 19.56 | 13.40 | 0.98× | 1.47× | 2/5 | 5/5 |
| self-many-group | 47.37 | 41.15 | 45.59 | 0.98× | 0.94× | 2/5 | 2/5 |
| self-spread-group | 15.87 | 22.02 | 14.38 | 1.01× | 1.48× | 3/5 | 5/5 |
| report-Q15-8 | 54.08 | 66.27 | 51.78 | 1.04× | 1.29× | 4/5 | 5/5 |
| report-Q14-8 | 48.70 | 71.29 | 47.75 | 1.01× | 1.49× | 3/5 | 5/5 |
| top8 | 34.74 | 44.90 | 42.80 | 0.94× | 1.14× | 1/5 | 4/5 |
| phrases8 | 36.53 | 52.10 | 31.38 | 1.09× | 1.63× | 4/5 | 5/5 |
| Q38 Title ranking | 12.76 | 35.00 | 12.99 | 1.02× | 2.69× | 3/5 | 5/5 |
| Q37 URL ranking | 40.12 | 69.31 | 33.47 | 1.05× | 2.07× | 4/5 | 5/5 |
| report-Q15-100 | 457.75 | 822.89 | 404.22 | 1.17× | 1.77× | 3/5 | 5/5 |
| report-Q14-100 | 450.01 | 1019.64 | 460.59 | 0.99× | 1.97× | 2/5 | 5/5 |
| Q13 phrase ranking | 296.12 | 462.28 | 278.29 | 1.01× | 1.54× | 3/5 | 4/5 |
| Q6 distinct phrases | 253.90 | 386.25 | 328.17 | 0.77× | 1.18× | 2/5 | 4/5 |

[cover47-b](cover47-b.csv)

