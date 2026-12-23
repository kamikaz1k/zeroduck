### set-bit versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 51.90 | 58.35 | 52.47 | 1.00× | 1.11× | 5/8 | 8/8 |
| report-Q14-8 | 52.44 | 73.21 | 51.02 | 1.04× | 1.47× | 5/8 | 8/8 |
| Q38 Title ranking | 12.48 | 32.97 | 13.16 | 0.96× | 2.56× | 2/8 | 8/8 |
| Q37 URL ranking | 28.19 | 60.46 | 30.57 | 0.97× | 2.14× | 4/8 | 8/8 |
| top8 | 32.36 | 40.60 | 33.38 | 0.98× | 1.18× | 3/8 | 8/8 |
| Q13 phrase ranking | 264.64 | 383.49 | 248.71 | 1.01× | 1.50× | 4/8 | 8/8 |
| short-collisions-exact | 2.59 | 3.27 | 2.97 | 0.93× | 1.07× | 3/8 | 5/8 |
| short-be7-exact | 1.61 | 3.69 | 1.62 | 0.97× | 2.24× | 3/8 | 8/8 |
| short-le3-exact | 1.61 | 3.73 | 1.57 | 1.02× | 2.35× | 5/8 | 8/8 |
| self-hot-exact | 10.03 | 20.83 | 11.17 | 0.96× | 1.87× | 3/8 | 8/8 |
| self-dict-exact | 2.66 | 5.22 | 2.59 | 1.06× | 2.08× | 4/8 | 8/8 |
| self-spread-exact | 8.57 | 18.27 | 9.16 | 0.94× | 1.95× | 1/8 | 8/8 |
| self-many-exact | 29.16 | 36.87 | 30.56 | 0.98× | 1.21× | 3/8 | 8/8 |
| exact-MobilePhoneModel-8 | 1.30 | 5.48 | 1.28 | 1.01× | 4.12× | 5/8 | 8/8 |
| exact-Referer-8 | 124.72 | 154.33 | 132.69 | 0.92× | 1.15× | 2/8 | 6/8 |
| exact-URL-8 | 115.00 | 136.64 | 112.52 | 1.01× | 1.19× | 5/8 | 8/8 |
| exact-Title-8 | 123.50 | 174.25 | 119.25 | 1.08× | 1.41× | 5/8 | 7/8 |
| phrases8 | 30.97 | 38.27 | 29.30 | 1.05× | 1.31× | 7/8 | 7/8 |
| Q6 distinct phrases | 243.85 | 375.35 | 240.53 | 1.04× | 1.57× | 6/8 | 8/8 |

[header46-b](header46-b.csv)

