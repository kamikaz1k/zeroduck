### cover-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 292.82 | 441.06 | 488.47 | 0.94× | 0.90× | 2/5 | 2/5 |
| Q13 phrase ranking | 301.41 | 537.74 | 309.03 | 0.95× | 1.44× | 2/5 | 5/5 |
| report-Q14-100 | 444.94 | 937.36 | 387.91 | 1.04× | 2.30× | 4/5 | 5/5 |
| report-Q15-100 | 431.96 | 939.50 | 402.42 | 1.13× | 2.39× | 4/5 | 5/5 |
| Q37 URL ranking | 29.09 | 61.09 | 29.82 | 0.99× | 2.05× | 2/5 | 5/5 |
| Q38 Title ranking | 12.69 | 33.62 | 13.08 | 0.97× | 2.57× | 1/5 | 5/5 |
| phrases8 | 31.59 | 49.43 | 30.30 | 1.02× | 1.42× | 3/5 | 4/5 |
| top8 | 36.89 | 44.44 | 34.67 | 1.01× | 1.28× | 3/5 | 4/5 |
| report-Q14-8 | 51.47 | 116.32 | 74.17 | 0.80× | 1.67× | 2/5 | 5/5 |
| report-Q15-8 | 52.97 | 62.40 | 51.84 | 0.97× | 1.21× | 2/5 | 4/5 |
| self-spread-group | 13.38 | 19.23 | 13.62 | 0.99× | 1.39× | 2/5 | 5/5 |
| self-many-group | 48.45 | 42.98 | 48.66 | 1.00× | 0.92× | 2/5 | 2/5 |
| self-hot-group | 20.96 | 40.55 | 22.18 | 0.94× | 1.70× | 2/5 | 5/5 |
| self-many-exact | 36.89 | 43.21 | 35.97 | 1.11× | 1.20× | 4/5 | 5/5 |
| many-dense-SNAPPY-group | 81.89 | 49.78 | 70.83 | 1.01× | 0.68× | 3/5 | 0/5 |
| exact-Title-8 | 140.15 | 194.19 | 127.93 | 1.00× | 1.46× | 2/5 | 5/5 |
| exact-URL-8 | 138.55 | 200.08 | 120.13 | 1.34× | 1.40× | 3/5 | 4/5 |
| exact-Referer-8 | 107.98 | 154.15 | 115.20 | 0.96× | 1.40× | 2/5 | 5/5 |
| short-be3-group | 2.73 | 4.28 | 2.57 | 1.06× | 1.65× | 3/5 | 5/5 |
| short-be7-group | 2.60 | 4.24 | 2.59 | 1.03× | 1.51× | 3/5 | 5/5 |
| short-be16-group | 6.10 | 4.42 | 5.74 | 1.06× | 0.77× | 5/5 | 0/5 |
| short-variable-group | 6.79 | 6.86 | 6.55 | 1.04× | 1.09× | 3/5 | 4/5 |
| short-collisions-exact | 3.05 | 4.09 | 3.51 | 0.96× | 1.09× | 2/5 | 5/5 |
| mix-long | 17.37 | 24.26 | 19.63 | 0.93× | 1.33× | 2/5 | 3/5 |

[cover47-a](cover47-a.csv)

