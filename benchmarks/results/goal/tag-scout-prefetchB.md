### tag-scout versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 24.93 | 17.35 | 24.65 | 1.02× | 0.67× | 3/5 | 1/5 |
| mix-long | 15.77 | 16.38 | 15.46 | 1.04× | 1.00× | 4/5 | 3/5 |
| mix-high | 15.76 | 10.56 | 16.09 | 0.98× | 0.68× | 2/5 | 0/5 |
| short-be3-group | 3.00 | 4.54 | 3.09 | 1.03× | 1.48× | 3/5 | 5/5 |
| short-collisions-exact | 2.53 | 3.15 | 2.85 | 0.87× | 1.11× | 1/5 | 3/5 |
| short-be7-group | 2.49 | 3.87 | 2.55 | 0.98× | 1.52× | 1/5 | 5/5 |
| exact-Referer-8 | 115.06 | 141.79 | 107.51 | 1.04× | 1.31× | 4/5 | 5/5 |
| exact-URL-8 | 105.68 | 160.93 | 110.28 | 1.00× | 1.38× | 3/5 | 4/5 |
| exact-Title-8 | 138.41 | 184.47 | 113.77 | 1.20× | 1.56× | 4/5 | 5/5 |
| many-dense-SNAPPY-group | 75.66 | 51.84 | 93.45 | 0.79× | 0.60× | 1/5 | 0/5 |
| self-many-exact | 45.74 | 40.79 | 39.35 | 1.71× | 1.43× | 4/5 | 5/5 |
| self-hot-group | 13.11 | 18.91 | 13.85 | 0.95× | 1.37× | 0/5 | 5/5 |
| self-many-group | 43.95 | 42.61 | 44.92 | 0.97× | 0.94× | 2/5 | 0/5 |
| self-spread-group | 13.15 | 19.30 | 13.88 | 0.87× | 1.29× | 2/5 | 5/5 |
| report-Q15-8 | 51.38 | 57.78 | 53.84 | 0.98× | 1.06× | 0/5 | 3/5 |
| report-Q14-8 | 48.26 | 102.34 | 47.25 | 1.05× | 1.95× | 5/5 | 5/5 |
| top8 | 31.90 | 40.39 | 31.90 | 1.00× | 1.30× | 2/5 | 5/5 |
| phrases8 | 28.64 | 37.73 | 28.70 | 1.02× | 1.33× | 3/5 | 5/5 |
| Q38 Title ranking | 14.06 | 36.91 | 13.81 | 1.00× | 2.59× | 3/5 | 5/5 |
| Q37 URL ranking | 25.68 | 54.72 | 26.49 | 0.97× | 2.07× | 2/5 | 5/5 |
| report-Q15-100 | 406.64 | 579.48 | 430.61 | 0.97× | 1.45× | 2/5 | 4/5 |
| report-Q14-100 | 413.06 | 1100.22 | 449.68 | 0.87× | 2.28× | 1/5 | 5/5 |
| Q13 phrase ranking | 240.61 | 429.88 | 263.10 | 0.88× | 1.50× | 1/5 | 5/5 |
| Q6 distinct phrases | 257.04 | 375.72 | 233.52 | 1.10× | 1.61× | 4/5 | 5/5 |
| large-24-exact | 790.46 | 302.09 | 781.25 | 1.03× | 0.37× | 4/5 | 0/5 |
| large-17-group | 448.30 | 234.15 | 433.73 | 1.02× | 0.49× | 3/5 | 1/5 |
| large-8-exact | 130.39 | 77.46 | 135.83 | 0.91× | 0.55× | 2/5 | 0/5 |

[ahead47-b](ahead47-b.csv)

