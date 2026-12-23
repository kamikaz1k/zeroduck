### tag-ahead versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 24.93 | 17.35 | 24.73 | 1.02× | 0.68× | 3/5 | 1/5 |
| mix-long | 15.77 | 16.38 | 15.74 | 1.01× | 1.00× | 4/5 | 2/5 |
| mix-high | 15.76 | 10.56 | 18.64 | 0.87× | 0.61× | 1/5 | 0/5 |
| short-be3-group | 3.00 | 4.54 | 3.15 | 1.00× | 1.62× | 2/5 | 5/5 |
| short-collisions-exact | 2.53 | 3.15 | 2.50 | 1.01× | 1.25× | 3/5 | 5/5 |
| short-be7-group | 2.49 | 3.87 | 2.52 | 0.99× | 1.57× | 2/5 | 5/5 |
| exact-Referer-8 | 115.06 | 141.79 | 106.86 | 1.08× | 1.34× | 3/5 | 5/5 |
| exact-URL-8 | 105.68 | 160.93 | 135.30 | 0.90× | 1.19× | 1/5 | 4/5 |
| exact-Title-8 | 138.41 | 184.47 | 127.43 | 1.11× | 1.54× | 4/5 | 5/5 |
| many-dense-SNAPPY-group | 75.66 | 51.84 | 87.56 | 0.84× | 0.57× | 0/5 | 0/5 |
| self-many-exact | 45.74 | 40.79 | 29.06 | 1.70× | 1.45× | 5/5 | 5/5 |
| self-hot-group | 13.11 | 18.91 | 13.45 | 0.98× | 1.41× | 0/5 | 5/5 |
| self-many-group | 43.95 | 42.61 | 43.43 | 1.02× | 0.93× | 4/5 | 1/5 |
| self-spread-group | 13.15 | 19.30 | 12.73 | 1.04× | 1.45× | 3/5 | 5/5 |
| report-Q15-8 | 51.38 | 57.78 | 52.84 | 0.96× | 1.08× | 0/5 | 5/5 |
| report-Q14-8 | 48.26 | 102.34 | 47.21 | 1.03× | 1.59× | 4/5 | 5/5 |
| top8 | 31.90 | 40.39 | 32.19 | 0.99× | 1.28× | 2/5 | 5/5 |
| phrases8 | 28.64 | 37.73 | 28.14 | 1.01× | 1.34× | 3/5 | 5/5 |
| Q38 Title ranking | 14.06 | 36.91 | 13.26 | 1.04× | 2.73× | 4/5 | 5/5 |
| Q37 URL ranking | 25.68 | 54.72 | 26.86 | 0.96× | 2.04× | 2/5 | 5/5 |
| report-Q15-100 | 406.64 | 579.48 | 463.72 | 0.94× | 1.35× | 1/5 | 4/5 |
| report-Q14-100 | 413.06 | 1100.22 | 406.14 | 1.03× | 2.67× | 3/5 | 5/5 |
| Q13 phrase ranking | 240.61 | 429.88 | 244.55 | 0.95× | 1.62× | 1/5 | 5/5 |
| Q6 distinct phrases | 257.04 | 375.72 | 235.11 | 1.11× | 1.55× | 5/5 | 5/5 |
| large-24-exact | 790.46 | 302.09 | 766.85 | 0.99× | 0.39× | 2/5 | 0/5 |
| large-17-group | 448.30 | 234.15 | 464.06 | 1.02× | 0.50× | 3/5 | 1/5 |
| large-8-exact | 130.39 | 77.46 | 127.89 | 1.02× | 0.61× | 3/5 | 0/5 |

[ahead47-b](ahead47-b.csv)

