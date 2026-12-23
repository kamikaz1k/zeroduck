### tag-wide versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 245.03 | 82.43 | 132.73 | 1.66× | 0.60× | 12/12 | 0/12 |
| large-17-group | 752.19 | 214.55 | 419.28 | 1.98× | 0.59× | 12/12 | 2/12 |
| large-24-exact | 1376.75 | 306.78 | 569.77 | 2.41× | 0.51× | 12/12 | 0/12 |
| Q6 distinct phrases | 248.40 | 402.79 | 254.96 | 0.94× | 1.54× | 5/12 | 9/12 |
| Q13 phrase ranking | 268.90 | 408.48 | 275.96 | 1.00× | 1.56× | 5/12 | 12/12 |
| report-Q14-100 | 454.68 | 942.11 | 409.00 | 1.03× | 2.34× | 6/12 | 12/12 |
| report-Q15-100 | 417.02 | 740.81 | 493.83 | 0.90× | 1.42× | 5/12 | 11/12 |
| Q37 URL ranking | 26.88 | 55.38 | 27.25 | 0.98× | 2.03× | 4/12 | 12/12 |
| Q38 Title ranking | 14.07 | 37.43 | 14.13 | 1.00× | 2.75× | 6/12 | 12/12 |
| phrases8 | 28.63 | 35.84 | 28.99 | 0.98× | 1.24× | 5/12 | 12/12 |
| top8 | 32.81 | 41.14 | 33.08 | 0.98× | 1.23× | 4/12 | 11/12 |
| report-Q14-8 | 50.60 | 85.90 | 51.32 | 1.01× | 1.65× | 6/12 | 12/12 |
| report-Q15-8 | 55.02 | 63.56 | 52.90 | 1.01× | 1.17× | 7/12 | 12/12 |
| self-spread-group | 12.84 | 20.40 | 13.38 | 0.99× | 1.55× | 5/12 | 12/12 |
| self-many-group | 50.17 | 42.11 | 46.01 | 1.06× | 0.90× | 9/12 | 2/12 |
| self-hot-group | 14.85 | 22.78 | 14.16 | 0.98× | 1.48× | 3/12 | 12/12 |
| self-many-exact | 32.78 | 39.59 | 31.21 | 1.04× | 1.28× | 10/12 | 11/12 |
| many-dense-SNAPPY-group | 88.38 | 48.88 | 83.86 | 1.03× | 0.57× | 6/12 | 0/12 |
| exact-Title-8 | 127.49 | 170.92 | 126.09 | 0.99× | 1.38× | 6/12 | 11/12 |
| exact-URL-8 | 120.30 | 152.42 | 131.56 | 0.93× | 1.18× | 2/12 | 10/12 |
| exact-Referer-8 | 134.02 | 175.44 | 129.36 | 1.01× | 1.36× | 7/12 | 12/12 |
| short-be7-group | 3.25 | 4.60 | 3.11 | 1.01× | 1.53× | 6/12 | 12/12 |
| short-collisions-exact | 3.59 | 3.66 | 3.56 | 0.99× | 1.01× | 4/12 | 7/12 |

[tag47-a](tag47-a.csv) · [tag47-b](tag47-b.csv)

