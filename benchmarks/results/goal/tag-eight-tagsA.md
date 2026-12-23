### tag-eight versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 263.70 | 82.64 | 126.17 | 1.82× | 0.65× | 5/6 | 1/6 |
| large-17-group | 820.08 | 292.40 | 430.09 | 1.76× | 0.56× | 5/6 | 0/6 |
| large-24-exact | 1254.47 | 306.78 | 729.41 | 1.66× | 0.38× | 6/6 | 0/6 |
| Q6 distinct phrases | 241.43 | 394.94 | 281.02 | 1.07× | 1.43× | 4/6 | 5/6 |
| Q13 phrase ranking | 253.04 | 390.89 | 236.75 | 1.03× | 1.63× | 5/6 | 6/6 |
| report-Q14-100 | 426.37 | 940.96 | 418.78 | 1.03× | 2.12× | 4/6 | 6/6 |
| report-Q15-100 | 415.64 | 769.05 | 432.65 | 0.95× | 1.84× | 1/6 | 6/6 |
| Q37 URL ranking | 28.91 | 55.38 | 27.08 | 1.06× | 2.06× | 5/6 | 6/6 |
| Q38 Title ranking | 15.41 | 42.08 | 16.02 | 0.92× | 2.60× | 2/6 | 6/6 |
| phrases8 | 28.63 | 36.14 | 28.40 | 0.99× | 1.25× | 2/6 | 6/6 |
| top8 | 32.88 | 41.14 | 32.40 | 1.01× | 1.26× | 5/6 | 5/6 |
| report-Q14-8 | 53.57 | 105.19 | 53.33 | 1.04× | 1.58× | 4/6 | 5/6 |
| report-Q15-8 | 56.94 | 66.34 | 52.85 | 1.02× | 1.26× | 4/6 | 6/6 |
| self-spread-group | 12.57 | 19.75 | 12.34 | 1.01× | 1.57× | 5/6 | 6/6 |
| self-many-group | 47.66 | 41.91 | 45.01 | 1.04× | 0.90× | 5/6 | 0/6 |
| self-hot-group | 15.11 | 22.25 | 14.62 | 1.00× | 1.52× | 3/6 | 6/6 |
| self-many-exact | 30.85 | 36.64 | 27.55 | 1.12× | 1.35× | 5/6 | 6/6 |
| many-dense-SNAPPY-group | 82.88 | 47.27 | 78.97 | 1.18× | 0.62× | 4/6 | 0/6 |
| exact-Title-8 | 123.75 | 169.12 | 118.59 | 1.04× | 1.40× | 4/6 | 6/6 |
| exact-URL-8 | 119.81 | 150.85 | 110.56 | 1.06× | 1.37× | 4/6 | 5/6 |
| exact-Referer-8 | 139.89 | 180.91 | 118.27 | 1.12× | 1.39× | 5/6 | 6/6 |
| short-be7-group | 3.43 | 4.76 | 3.39 | 1.08× | 1.56× | 5/6 | 6/6 |
| short-collisions-exact | 3.46 | 3.70 | 3.53 | 0.98× | 1.04× | 1/6 | 5/6 |

[tag47-a](tag47-a.csv)

