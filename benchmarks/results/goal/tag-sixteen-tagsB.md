### tag-sixteen versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.74 | 3.66 | 3.85 | 1.03× | 0.99× | 4/6 | 3/6 |
| short-be7-group | 2.70 | 4.29 | 2.58 | 1.01× | 1.64× | 3/6 | 6/6 |
| exact-Referer-8 | 129.41 | 175.44 | 111.22 | 1.19× | 1.55× | 6/6 | 6/6 |
| exact-URL-8 | 128.87 | 159.44 | 107.69 | 1.13× | 1.51× | 4/6 | 5/6 |
| exact-Title-8 | 139.27 | 190.96 | 151.22 | 0.98× | 1.28× | 3/6 | 5/6 |
| many-dense-SNAPPY-group | 92.69 | 50.40 | 76.19 | 1.18× | 0.66× | 5/6 | 0/6 |
| self-many-exact | 37.99 | 47.07 | 32.58 | 1.17× | 1.49× | 4/6 | 5/6 |
| self-hot-group | 14.85 | 27.02 | 15.29 | 0.99× | 1.67× | 3/6 | 6/6 |
| self-many-group | 52.73 | 43.99 | 48.30 | 1.07× | 0.99× | 4/6 | 3/6 |
| self-spread-group | 13.82 | 20.69 | 13.89 | 1.00× | 1.51× | 3/6 | 6/6 |
| report-Q15-8 | 53.50 | 63.39 | 53.10 | 1.03× | 1.14× | 4/6 | 6/6 |
| report-Q14-8 | 49.90 | 77.34 | 50.49 | 1.00× | 1.53× | 2/6 | 6/6 |
| top8 | 32.55 | 42.96 | 33.52 | 1.00× | 1.23× | 3/6 | 6/6 |
| phrases8 | 28.58 | 35.84 | 28.22 | 1.02× | 1.27× | 4/6 | 6/6 |
| Q38 Title ranking | 13.39 | 36.22 | 12.85 | 0.98× | 2.74× | 2/6 | 6/6 |
| Q37 URL ranking | 26.74 | 55.81 | 26.36 | 1.01× | 2.12× | 4/6 | 6/6 |
| report-Q15-100 | 425.07 | 595.07 | 428.56 | 0.99× | 1.42× | 3/6 | 6/6 |
| report-Q14-100 | 454.68 | 1052.02 | 437.95 | 0.98× | 2.50× | 3/6 | 6/6 |
| Q13 phrase ranking | 307.19 | 468.28 | 261.70 | 1.16× | 1.70× | 4/6 | 6/6 |
| Q6 distinct phrases | 249.14 | 404.76 | 269.28 | 0.97× | 1.61× | 2/6 | 5/6 |
| large-24-exact | 1446.73 | 313.80 | 886.95 | 1.63× | 0.34× | 6/6 | 0/6 |
| large-17-group | 714.62 | 208.36 | 512.48 | 1.42× | 0.42× | 6/6 | 0/6 |
| large-8-exact | 245.03 | 80.99 | 126.13 | 1.90× | 0.60× | 5/6 | 1/6 |

[tag47-b](tag47-b.csv)

