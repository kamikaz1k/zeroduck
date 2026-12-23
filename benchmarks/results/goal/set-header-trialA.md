### set-header versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 270.35 | 386.31 | 252.46 | 1.03× | 1.57× | 4/8 | 8/8 |
| phrases8 | 29.93 | 41.06 | 29.32 | 1.02× | 1.41× | 6/8 | 8/8 |
| exact-Title-8 | 121.61 | 165.30 | 122.21 | 1.04× | 1.40× | 5/8 | 8/8 |
| exact-URL-8 | 117.85 | 141.12 | 115.66 | 0.99× | 1.18× | 4/8 | 7/8 |
| exact-Referer-8 | 118.19 | 149.76 | 118.78 | 1.00× | 1.28× | 4/8 | 8/8 |
| exact-MobilePhoneModel-8 | 1.38 | 5.74 | 1.40 | 1.03× | 3.99× | 5/8 | 8/8 |
| self-many-exact | 30.60 | 37.21 | 30.37 | 0.99× | 1.19× | 3/8 | 8/8 |
| self-spread-exact | 8.87 | 17.54 | 8.61 | 1.03× | 2.03× | 6/8 | 8/8 |
| self-dict-exact | 2.16 | 4.68 | 2.13 | 1.02× | 2.28× | 4/8 | 8/8 |
| self-hot-exact | 8.61 | 17.18 | 8.59 | 1.01× | 2.00× | 5/8 | 8/8 |
| short-le3-exact | 1.47 | 3.45 | 1.53 | 0.96× | 2.34× | 0/8 | 8/8 |
| short-be7-exact | 2.51 | 5.49 | 2.61 | 0.93× | 2.00× | 3/8 | 8/8 |
| short-collisions-exact | 2.62 | 3.17 | 2.53 | 1.01× | 1.22× | 4/8 | 7/8 |
| Q13 phrase ranking | 255.02 | 377.08 | 264.78 | 0.98× | 1.44× | 3/8 | 8/8 |
| top8 | 32.28 | 39.53 | 32.68 | 0.99× | 1.21× | 4/8 | 8/8 |
| Q37 URL ranking | 26.30 | 51.32 | 25.71 | 0.98× | 2.00× | 3/8 | 7/8 |
| Q38 Title ranking | 12.60 | 33.02 | 12.57 | 0.99× | 2.60× | 3/8 | 8/8 |
| report-Q14-8 | 52.40 | 87.26 | 49.30 | 1.05× | 1.53× | 5/8 | 8/8 |
| report-Q15-8 | 51.92 | 61.42 | 54.04 | 0.99× | 1.11× | 4/8 | 7/8 |

[header46-a](header46-a.csv)

