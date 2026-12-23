### set-bit versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 270.35 | 386.31 | 252.34 | 1.00× | 1.49× | 4/8 | 8/8 |
| phrases8 | 29.93 | 41.06 | 29.13 | 1.03× | 1.38× | 5/8 | 8/8 |
| exact-Title-8 | 121.61 | 165.30 | 119.71 | 1.03× | 1.33× | 5/8 | 8/8 |
| exact-URL-8 | 117.85 | 141.12 | 116.19 | 1.00× | 1.21× | 4/8 | 8/8 |
| exact-Referer-8 | 118.19 | 149.76 | 117.47 | 1.01× | 1.25× | 4/8 | 8/8 |
| exact-MobilePhoneModel-8 | 1.38 | 5.74 | 1.33 | 1.05× | 4.28× | 5/8 | 8/8 |
| self-many-exact | 30.60 | 37.21 | 30.84 | 0.98× | 1.17× | 4/8 | 8/8 |
| self-spread-exact | 8.87 | 17.54 | 9.14 | 0.95× | 1.91× | 2/8 | 8/8 |
| self-dict-exact | 2.16 | 4.68 | 2.16 | 0.99× | 2.18× | 4/8 | 8/8 |
| self-hot-exact | 8.61 | 17.18 | 9.17 | 0.93× | 1.89× | 1/8 | 8/8 |
| short-le3-exact | 1.47 | 3.45 | 1.50 | 0.98× | 2.45× | 3/8 | 8/8 |
| short-be7-exact | 2.51 | 5.49 | 2.90 | 0.92× | 2.03× | 3/8 | 8/8 |
| short-collisions-exact | 2.62 | 3.17 | 2.90 | 0.89× | 1.08× | 1/8 | 7/8 |
| Q13 phrase ranking | 255.02 | 377.08 | 252.19 | 0.97× | 1.45× | 2/8 | 7/8 |
| top8 | 32.28 | 39.53 | 32.53 | 0.99× | 1.23× | 2/8 | 8/8 |
| Q37 URL ranking | 26.30 | 51.32 | 26.32 | 0.97× | 1.95× | 2/8 | 8/8 |
| Q38 Title ranking | 12.60 | 33.02 | 12.84 | 0.98× | 2.62× | 3/8 | 8/8 |
| report-Q14-8 | 52.40 | 87.26 | 48.35 | 1.02× | 1.54× | 5/8 | 7/8 |
| report-Q15-8 | 51.92 | 61.42 | 52.89 | 1.03× | 1.16× | 6/8 | 8/8 |

[header46-a](header46-a.csv)

