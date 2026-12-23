### cover-match versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 292.82 | 441.06 | 281.40 | 1.01× | 1.59× | 3/5 | 4/5 |
| Q13 phrase ranking | 301.41 | 537.74 | 267.30 | 1.15× | 2.01× | 4/5 | 5/5 |
| report-Q14-100 | 444.94 | 937.36 | 431.49 | 1.06× | 2.39× | 3/5 | 5/5 |
| report-Q15-100 | 431.96 | 939.50 | 487.53 | 1.05× | 2.30× | 3/5 | 4/5 |
| Q37 URL ranking | 29.09 | 61.09 | 29.27 | 0.99× | 1.92× | 2/5 | 5/5 |
| Q38 Title ranking | 12.69 | 33.62 | 12.68 | 1.01× | 2.53× | 3/5 | 5/5 |
| phrases8 | 31.59 | 49.43 | 31.91 | 1.12× | 1.52× | 3/5 | 4/5 |
| top8 | 36.89 | 44.44 | 33.25 | 1.02× | 1.20× | 4/5 | 5/5 |
| report-Q14-8 | 51.47 | 116.32 | 56.87 | 1.01× | 1.92× | 3/5 | 5/5 |
| report-Q15-8 | 52.97 | 62.40 | 59.65 | 0.99× | 1.18× | 2/5 | 3/5 |
| self-spread-group | 13.38 | 19.23 | 12.41 | 1.04× | 1.55× | 3/5 | 5/5 |
| self-many-group | 48.45 | 42.98 | 47.25 | 1.03× | 0.96× | 3/5 | 2/5 |
| self-hot-group | 20.96 | 40.55 | 27.73 | 0.82× | 1.59× | 2/5 | 5/5 |
| self-many-exact | 36.89 | 43.21 | 32.81 | 1.14× | 1.54× | 4/5 | 5/5 |
| many-dense-SNAPPY-group | 81.89 | 49.78 | 71.61 | 1.04× | 0.66× | 3/5 | 0/5 |
| exact-Title-8 | 140.15 | 194.19 | 121.58 | 1.02× | 1.62× | 3/5 | 5/5 |
| exact-URL-8 | 138.55 | 200.08 | 110.83 | 1.19× | 1.81× | 5/5 | 5/5 |
| exact-Referer-8 | 107.98 | 154.15 | 130.77 | 0.92× | 1.33× | 2/5 | 4/5 |
| short-be3-group | 2.73 | 4.28 | 2.83 | 0.96× | 1.59× | 2/5 | 5/5 |
| short-be7-group | 2.60 | 4.24 | 2.61 | 1.00× | 1.52× | 2/5 | 5/5 |
| short-be16-group | 6.10 | 4.42 | 5.79 | 1.06× | 0.73× | 3/5 | 0/5 |
| short-variable-group | 6.79 | 6.86 | 6.73 | 1.01× | 1.01× | 3/5 | 3/5 |
| short-collisions-exact | 3.05 | 4.09 | 2.68 | 0.94× | 1.40× | 1/5 | 3/5 |
| mix-long | 17.37 | 24.26 | 18.67 | 0.94× | 1.36× | 1/5 | 3/5 |

[cover47-a](cover47-a.csv)

