### set-bit versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.75 | 381.29 | 250.45 | 1.03× | 1.52× | 10/16 | 16/16 |
| phrases8 | 30.47 | 38.99 | 29.13 | 1.03× | 1.32× | 12/16 | 15/16 |
| exact-Title-8 | 122.52 | 168.36 | 119.71 | 1.05× | 1.36× | 10/16 | 15/16 |
| exact-URL-8 | 116.23 | 139.75 | 115.04 | 1.00× | 1.19× | 9/16 | 16/16 |
| exact-Referer-8 | 123.05 | 151.87 | 128.21 | 0.96× | 1.20× | 6/16 | 14/16 |
| exact-MobilePhoneModel-8 | 1.33 | 5.53 | 1.30 | 1.03× | 4.25× | 10/16 | 16/16 |
| self-many-exact | 29.81 | 37.21 | 30.70 | 0.98× | 1.20× | 7/16 | 16/16 |
| self-spread-exact | 8.60 | 17.84 | 9.16 | 0.94× | 1.92× | 3/16 | 16/16 |
| self-dict-exact | 2.36 | 5.05 | 2.20 | 1.00× | 2.12× | 8/16 | 16/16 |
| self-hot-exact | 8.74 | 18.13 | 9.52 | 0.94× | 1.88× | 4/16 | 16/16 |
| short-le3-exact | 1.51 | 3.62 | 1.55 | 1.00× | 2.38× | 8/16 | 16/16 |
| short-be7-exact | 2.13 | 4.40 | 2.16 | 0.97× | 2.19× | 6/16 | 16/16 |
| short-collisions-exact | 2.60 | 3.21 | 2.93 | 0.91× | 1.08× | 4/16 | 12/16 |
| Q13 phrase ranking | 255.32 | 381.53 | 251.00 | 0.98× | 1.46× | 6/16 | 15/16 |
| top8 | 32.28 | 39.82 | 32.77 | 0.99× | 1.21× | 5/16 | 16/16 |
| Q37 URL ranking | 27.63 | 55.07 | 26.64 | 0.97× | 2.06× | 6/16 | 16/16 |
| Q38 Title ranking | 12.57 | 32.97 | 12.94 | 0.97× | 2.57× | 5/16 | 16/16 |
| report-Q14-8 | 52.40 | 74.49 | 50.48 | 1.03× | 1.51× | 10/16 | 15/16 |
| report-Q15-8 | 51.90 | 58.35 | 52.47 | 1.01× | 1.12× | 11/16 | 16/16 |

[header46-a](header46-a.csv) · [header46-b](header46-b.csv)

