### gate-narrow versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 71.93 | 86.53 | 84.62 | 1.00× | 0.98× | 5/9 | 4/9 |
| report-Q11-8 | 13.11 | 15.94 | 10.75 | 1.08× | 1.47× | 7/9 | 8/9 |
| top8 | 49.26 | 67.09 | 61.49 | 0.90× | 1.26× | 4/9 | 6/9 |
| phrases8 | 55.17 | 52.41 | 37.93 | 1.30× | 1.29× | 7/9 | 7/9 |
| exact-Title-8 | 566.71 | 1079.01 | 842.49 | 1.18× | 0.82× | 5/9 | 4/9 |
| exact-MobilePhoneModel-8 | 7.20 | 25.94 | 9.05 | 1.13× | 3.19× | 5/9 | 9/9 |
| mix-many | 528.34 | 59.02 | 195.45 | 2.82× | 0.31× | 7/9 | 1/9 |
| mix-high | 99.62 | 25.30 | 235.82 | 0.75× | 0.21× | 2/9 | 0/9 |
| mix-dense | 18.97 | 6.95 | 16.89 | 0.96× | 0.39× | 3/9 | 0/9 |
| mix-long | 29.65 | 21.20 | 23.45 | 1.22× | 0.96× | 5/9 | 3/9 |
| self-spread-group | 20.19 | 40.13 | 23.22 | 0.79× | 1.47× | 0/9 | 9/9 |
| short-le7-exact | 10.87 | 10.78 | 48.26 | 0.90× | 0.18× | 3/9 | 1/9 |
| short-be5-group | 4.17 | 6.84 | 4.93 | 0.88× | 1.54× | 3/9 | 8/9 |
| short-digits-group | 7.96 | 6.96 | 6.70 | 1.00× | 1.06× | 5/9 | 6/9 |
| short-utf8-exact | 3.67 | 7.82 | 4.77 | 1.02× | 1.45× | 5/9 | 8/9 |
| short-variable-group | 55.12 | 10.21 | 34.40 | 1.93× | 0.51× | 6/9 | 1/9 |
| short-letters-group | 5.71 | 8.42 | 7.05 | 1.13× | 1.55× | 6/9 | 7/9 |
| short-single-group | 2.92 | 5.48 | 3.00 | 1.04× | 1.69× | 5/9 | 9/9 |
| short-le3-group | 8.77 | 6.25 | 4.21 | 2.20× | 1.47× | 9/9 | 8/9 |
| short-be3-exact | 3.57 | 6.79 | 3.52 | 1.11× | 2.05× | 5/9 | 8/9 |
| short-le2-exact | 5.92 | 9.13 | 5.87 | 1.20× | 1.63× | 5/9 | 8/9 |
| short-be2-group | 7.61 | 11.93 | 11.06 | 0.94× | 1.45× | 4/9 | 7/9 |

[narrow46-b](narrow46-b.csv)

