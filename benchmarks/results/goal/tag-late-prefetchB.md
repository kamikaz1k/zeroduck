### tag-late versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 24.93 | 17.35 | 24.14 | 1.04× | 0.71× | 4/5 | 1/5 |
| mix-long | 15.77 | 16.38 | 15.47 | 1.07× | 1.08× | 4/5 | 3/5 |
| mix-high | 15.76 | 10.56 | 15.21 | 1.07× | 0.66× | 3/5 | 0/5 |
| short-be3-group | 3.00 | 4.54 | 2.90 | 1.07× | 1.62× | 3/5 | 5/5 |
| short-collisions-exact | 2.53 | 3.15 | 2.71 | 0.93× | 1.16× | 2/5 | 4/5 |
| short-be7-group | 2.49 | 3.87 | 2.48 | 1.02× | 1.58× | 3/5 | 5/5 |
| exact-Referer-8 | 115.06 | 141.79 | 116.48 | 1.01× | 1.25× | 3/5 | 4/5 |
| exact-URL-8 | 105.68 | 160.93 | 126.88 | 0.88× | 1.23× | 2/5 | 5/5 |
| exact-Title-8 | 138.41 | 184.47 | 119.56 | 1.16× | 1.60× | 3/5 | 5/5 |
| many-dense-SNAPPY-group | 75.66 | 51.84 | 82.56 | 0.90× | 0.55× | 0/5 | 0/5 |
| self-many-exact | 45.74 | 40.79 | 41.34 | 1.57× | 1.39× | 3/5 | 4/5 |
| self-hot-group | 13.11 | 18.91 | 13.08 | 1.02× | 1.45× | 4/5 | 5/5 |
| self-many-group | 43.95 | 42.61 | 46.94 | 0.96× | 0.87× | 1/5 | 0/5 |
| self-spread-group | 13.15 | 19.30 | 12.45 | 1.05× | 1.56× | 4/5 | 5/5 |
| report-Q15-8 | 51.38 | 57.78 | 50.42 | 1.02× | 1.13× | 4/5 | 4/5 |
| report-Q14-8 | 48.26 | 102.34 | 47.98 | 1.00× | 1.57× | 2/5 | 4/5 |
| top8 | 31.90 | 40.39 | 32.29 | 0.99× | 1.22× | 2/5 | 5/5 |
| phrases8 | 28.64 | 37.73 | 28.65 | 1.00× | 1.30× | 2/5 | 5/5 |
| Q38 Title ranking | 14.06 | 36.91 | 13.52 | 1.04× | 2.62× | 3/5 | 5/5 |
| Q37 URL ranking | 25.68 | 54.72 | 25.77 | 1.00× | 2.09× | 3/5 | 5/5 |
| report-Q15-100 | 406.64 | 579.48 | 434.99 | 0.95× | 1.35× | 0/5 | 4/5 |
| report-Q14-100 | 413.06 | 1100.22 | 426.24 | 0.92× | 2.67× | 1/5 | 5/5 |
| Q13 phrase ranking | 240.61 | 429.88 | 238.01 | 1.01× | 1.83× | 3/5 | 5/5 |
| Q6 distinct phrases | 257.04 | 375.72 | 235.96 | 1.09× | 1.69× | 4/5 | 4/5 |
| large-24-exact | 790.46 | 302.09 | 851.95 | 0.89× | 0.35× | 2/5 | 0/5 |
| large-17-group | 448.30 | 234.15 | 444.17 | 1.01× | 0.56× | 3/5 | 1/5 |
| large-8-exact | 130.39 | 77.46 | 121.94 | 1.07× | 0.61× | 3/5 | 0/5 |

[ahead47-b](ahead47-b.csv)

