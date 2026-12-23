### cover-copy versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 292.82 | 441.06 | 268.30 | 1.05× | 1.80× | 3/5 | 4/5 |
| Q13 phrase ranking | 301.41 | 537.74 | 273.88 | 1.20× | 1.68× | 3/5 | 5/5 |
| report-Q14-100 | 444.94 | 937.36 | 463.63 | 0.96× | 2.02× | 2/5 | 5/5 |
| report-Q15-100 | 431.96 | 939.50 | 589.50 | 0.74× | 1.40× | 2/5 | 5/5 |
| Q37 URL ranking | 29.09 | 61.09 | 27.36 | 1.03× | 2.09× | 3/5 | 5/5 |
| Q38 Title ranking | 12.69 | 33.62 | 12.47 | 1.02× | 2.59× | 4/5 | 5/5 |
| phrases8 | 31.59 | 49.43 | 29.70 | 1.11× | 1.50× | 3/5 | 5/5 |
| top8 | 36.89 | 44.44 | 32.62 | 1.13× | 1.34× | 5/5 | 5/5 |
| report-Q14-8 | 51.47 | 116.32 | 57.75 | 0.90× | 1.73× | 0/5 | 5/5 |
| report-Q15-8 | 52.97 | 62.40 | 58.18 | 0.99× | 1.13× | 2/5 | 4/5 |
| self-spread-group | 13.38 | 19.23 | 12.56 | 1.03× | 1.54× | 3/5 | 5/5 |
| self-many-group | 48.45 | 42.98 | 44.51 | 1.01× | 0.99× | 3/5 | 2/5 |
| self-hot-group | 20.96 | 40.55 | 17.86 | 1.03× | 1.88× | 3/5 | 5/5 |
| self-many-exact | 36.89 | 43.21 | 44.11 | 0.85× | 0.90× | 2/5 | 2/5 |
| many-dense-SNAPPY-group | 81.89 | 49.78 | 82.99 | 0.97× | 0.61× | 2/5 | 0/5 |
| exact-Title-8 | 140.15 | 194.19 | 126.73 | 1.11× | 1.59× | 3/5 | 5/5 |
| exact-URL-8 | 138.55 | 200.08 | 120.87 | 1.10× | 1.67× | 3/5 | 4/5 |
| exact-Referer-8 | 107.98 | 154.15 | 114.52 | 0.98× | 1.40× | 2/5 | 5/5 |
| short-be3-group | 2.73 | 4.28 | 2.56 | 1.07× | 1.67× | 4/5 | 5/5 |
| short-be7-group | 2.60 | 4.24 | 2.65 | 0.99× | 1.58× | 2/5 | 5/5 |
| short-be16-group | 6.10 | 4.42 | 5.60 | 1.06× | 0.77× | 4/5 | 0/5 |
| short-variable-group | 6.79 | 6.86 | 6.01 | 1.14× | 1.16× | 5/5 | 5/5 |
| short-collisions-exact | 3.05 | 4.09 | 2.54 | 0.99× | 1.48× | 1/5 | 3/5 |
| mix-long | 17.37 | 24.26 | 23.35 | 0.75× | 1.07× | 0/5 | 3/5 |

[cover47-a](cover47-a.csv)

