### tag-four versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.74 | 3.66 | 3.81 | 1.04× | 1.01× | 4/6 | 3/6 |
| short-be7-group | 2.70 | 4.29 | 2.58 | 1.00× | 1.66× | 3/6 | 6/6 |
| exact-Referer-8 | 129.41 | 175.44 | 109.70 | 1.16× | 1.59× | 5/6 | 6/6 |
| exact-URL-8 | 128.87 | 159.44 | 123.88 | 1.07× | 1.27× | 4/6 | 6/6 |
| exact-Title-8 | 139.27 | 190.96 | 140.93 | 1.02× | 1.39× | 4/6 | 5/6 |
| many-dense-SNAPPY-group | 92.69 | 50.40 | 90.68 | 0.98× | 0.59× | 2/6 | 0/6 |
| self-many-exact | 37.99 | 47.07 | 35.53 | 1.15× | 1.33× | 5/6 | 5/6 |
| self-hot-group | 14.85 | 27.02 | 14.38 | 0.96× | 1.68× | 2/6 | 6/6 |
| self-many-group | 52.73 | 43.99 | 45.13 | 1.17× | 1.00× | 6/6 | 3/6 |
| self-spread-group | 13.82 | 20.69 | 14.23 | 0.98× | 1.52× | 3/6 | 6/6 |
| report-Q15-8 | 53.50 | 63.39 | 53.11 | 1.02× | 1.20× | 4/6 | 6/6 |
| report-Q14-8 | 49.90 | 77.34 | 48.45 | 1.03× | 1.62× | 6/6 | 6/6 |
| top8 | 32.55 | 42.96 | 34.93 | 0.98× | 1.25× | 2/6 | 6/6 |
| phrases8 | 28.58 | 35.84 | 28.69 | 1.00× | 1.26× | 3/6 | 6/6 |
| Q38 Title ranking | 13.39 | 36.22 | 13.81 | 0.95× | 2.69× | 2/6 | 6/6 |
| Q37 URL ranking | 26.74 | 55.81 | 27.42 | 0.95× | 2.12× | 2/6 | 6/6 |
| report-Q15-100 | 425.07 | 595.07 | 391.27 | 1.09× | 1.57× | 4/6 | 5/6 |
| report-Q14-100 | 454.68 | 1052.02 | 438.80 | 1.01× | 2.21× | 3/6 | 6/6 |
| Q13 phrase ranking | 307.19 | 468.28 | 255.39 | 1.25× | 1.92× | 5/6 | 6/6 |
| Q6 distinct phrases | 249.14 | 404.76 | 265.12 | 0.97× | 1.71× | 3/6 | 5/6 |
| large-24-exact | 1446.73 | 313.80 | 649.20 | 2.29× | 0.40× | 5/6 | 0/6 |
| large-17-group | 714.62 | 208.36 | 369.34 | 1.98× | 0.53× | 5/6 | 1/6 |
| large-8-exact | 245.03 | 80.99 | 148.72 | 1.82× | 0.58× | 5/6 | 0/6 |

[tag47-b](tag47-b.csv)

