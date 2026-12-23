### set-header versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.75 | 381.29 | 241.42 | 1.04× | 1.58× | 11/16 | 16/16 |
| phrases8 | 30.47 | 38.99 | 28.60 | 1.03× | 1.31× | 11/16 | 14/16 |
| exact-Title-8 | 122.52 | 168.36 | 118.55 | 1.04× | 1.40× | 10/16 | 16/16 |
| exact-URL-8 | 116.23 | 139.75 | 118.12 | 0.99× | 1.17× | 7/16 | 13/16 |
| exact-Referer-8 | 123.05 | 151.87 | 123.58 | 0.99× | 1.18× | 7/16 | 15/16 |
| exact-MobilePhoneModel-8 | 1.33 | 5.53 | 1.40 | 1.01× | 3.99× | 8/16 | 16/16 |
| self-many-exact | 29.81 | 37.21 | 29.58 | 0.99× | 1.20× | 6/16 | 16/16 |
| self-spread-exact | 8.60 | 17.84 | 8.64 | 1.00× | 2.05× | 7/16 | 16/16 |
| self-dict-exact | 2.36 | 5.05 | 2.34 | 1.03× | 2.11× | 9/16 | 16/16 |
| self-hot-exact | 8.74 | 18.13 | 8.82 | 1.01× | 1.98× | 9/16 | 16/16 |
| short-le3-exact | 1.51 | 3.62 | 1.56 | 0.98× | 2.30× | 4/16 | 16/16 |
| short-be7-exact | 2.13 | 4.40 | 2.13 | 0.97× | 2.19× | 7/16 | 16/16 |
| short-collisions-exact | 2.60 | 3.21 | 2.55 | 1.02× | 1.20× | 10/16 | 14/16 |
| Q13 phrase ranking | 255.32 | 381.53 | 264.78 | 0.99× | 1.46× | 8/16 | 16/16 |
| top8 | 32.28 | 39.82 | 32.40 | 1.00× | 1.22× | 9/16 | 16/16 |
| Q37 URL ranking | 27.63 | 55.07 | 28.96 | 0.95× | 2.01× | 4/16 | 15/16 |
| Q38 Title ranking | 12.57 | 32.97 | 12.66 | 0.99× | 2.63× | 7/16 | 16/16 |
| report-Q14-8 | 52.40 | 74.49 | 49.11 | 1.01× | 1.50× | 9/16 | 15/16 |
| report-Q15-8 | 51.90 | 58.35 | 52.39 | 1.01× | 1.11× | 9/16 | 13/16 |

[header46-a](header46-a.csv) · [header46-b](header46-b.csv)

