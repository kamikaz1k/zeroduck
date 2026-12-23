### tag-scout versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.49 | 74.14 | 123.78 | 0.98× | 0.62× | 2/5 | 0/5 |
| large-17-group | 430.27 | 220.01 | 522.39 | 0.82× | 0.41× | 1/5 | 0/5 |
| large-24-exact | 811.90 | 280.90 | 1008.50 | 0.86× | 0.36× | 1/5 | 0/5 |
| Q6 distinct phrases | 240.75 | 388.61 | 243.79 | 0.95× | 1.69× | 1/5 | 5/5 |
| Q13 phrase ranking | 237.40 | 426.60 | 232.50 | 0.98× | 1.83× | 2/5 | 4/5 |
| report-Q14-100 | 379.92 | 923.23 | 397.14 | 0.97× | 2.32× | 2/5 | 5/5 |
| report-Q15-100 | 414.80 | 616.14 | 405.27 | 1.08× | 1.44× | 3/5 | 5/5 |
| Q37 URL ranking | 28.96 | 59.31 | 26.53 | 1.00× | 2.01× | 3/5 | 5/5 |
| Q38 Title ranking | 12.21 | 33.16 | 12.66 | 0.97× | 2.70× | 2/5 | 5/5 |
| phrases8 | 32.12 | 51.97 | 33.10 | 1.03× | 1.57× | 3/5 | 5/5 |
| top8 | 32.42 | 39.11 | 32.20 | 1.00× | 1.21× | 3/5 | 5/5 |
| report-Q14-8 | 48.95 | 73.12 | 48.30 | 1.02× | 1.53× | 3/5 | 5/5 |
| report-Q15-8 | 55.62 | 62.02 | 52.87 | 1.04× | 1.19× | 3/5 | 5/5 |
| self-spread-group | 11.89 | 17.54 | 12.70 | 0.94× | 1.38× | 0/5 | 5/5 |
| self-many-group | 45.47 | 46.13 | 46.97 | 1.06× | 0.96× | 4/5 | 1/5 |
| self-hot-group | 13.53 | 18.73 | 13.73 | 0.97× | 1.36× | 0/5 | 5/5 |
| self-many-exact | 31.41 | 42.93 | 32.79 | 1.01× | 1.22× | 3/5 | 5/5 |
| many-dense-SNAPPY-group | 72.30 | 47.38 | 81.31 | 1.04× | 0.60× | 3/5 | 0/5 |
| exact-Title-8 | 114.23 | 170.43 | 128.49 | 1.02× | 1.46× | 3/5 | 4/5 |
| exact-URL-8 | 105.08 | 138.10 | 112.69 | 0.97× | 1.29× | 2/5 | 4/5 |
| exact-Referer-8 | 105.06 | 154.10 | 108.57 | 0.98× | 1.46× | 1/5 | 5/5 |
| short-be7-group | 2.96 | 4.26 | 3.19 | 1.00× | 1.34× | 3/5 | 5/5 |
| short-collisions-exact | 2.66 | 3.11 | 2.71 | 0.99× | 1.13× | 2/5 | 5/5 |
| short-be3-group | 3.16 | 4.72 | 3.03 | 0.99× | 1.53× | 2/5 | 5/5 |
| mix-high | 22.69 | 12.26 | 21.52 | 0.97× | 0.72× | 2/5 | 0/5 |
| mix-long | 16.01 | 17.21 | 16.72 | 1.04× | 0.88× | 3/5 | 2/5 |
| composite-wide | 24.13 | 18.13 | 25.43 | 0.99× | 0.71× | 2/5 | 0/5 |

[ahead47-a](ahead47-a.csv)

