### gate-narrow versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-be2-group | 4.66 | 7.11 | 4.68 | 1.02× | 1.44× | 10/18 | 16/18 |
| short-le2-exact | 3.94 | 7.53 | 3.10 | 1.21× | 2.23× | 12/18 | 17/18 |
| short-be3-exact | 3.26 | 6.31 | 3.28 | 1.13× | 2.02× | 11/18 | 16/18 |
| short-le3-group | 7.64 | 5.90 | 3.92 | 2.13× | 1.45× | 18/18 | 17/18 |
| short-single-group | 2.82 | 5.10 | 2.68 | 1.05× | 1.83× | 10/18 | 18/18 |
| short-letters-group | 3.96 | 5.47 | 3.91 | 1.07× | 1.41× | 12/18 | 16/18 |
| short-variable-group | 8.37 | 7.07 | 10.12 | 1.00× | 0.89× | 9/18 | 5/18 |
| short-utf8-exact | 3.07 | 4.77 | 3.85 | 0.98× | 1.45× | 7/18 | 15/18 |
| short-digits-group | 5.68 | 5.47 | 5.50 | 0.96× | 1.04× | 8/18 | 10/18 |
| short-be5-group | 3.98 | 6.24 | 3.95 | 1.00× | 1.35× | 9/18 | 16/18 |
| short-le7-exact | 8.96 | 6.41 | 8.05 | 0.94× | 0.79× | 6/18 | 1/18 |
| self-spread-group | 18.04 | 31.24 | 22.24 | 0.89× | 1.44× | 4/18 | 17/18 |
| mix-long | 22.41 | 20.56 | 22.44 | 0.99× | 0.96× | 9/18 | 6/18 |
| mix-dense | 15.71 | 6.36 | 13.98 | 0.99× | 0.46× | 8/18 | 0/18 |
| mix-high | 37.40 | 17.13 | 31.49 | 0.93× | 0.44× | 7/18 | 1/18 |
| mix-many | 76.38 | 19.43 | 50.57 | 1.39× | 0.57× | 12/18 | 1/18 |
| exact-MobilePhoneModel-8 | 2.77 | 10.36 | 2.99 | 1.07× | 3.89× | 12/18 | 18/18 |
| exact-Title-8 | 337.62 | 459.33 | 344.40 | 0.89× | 1.16× | 7/18 | 10/18 |
| phrases8 | 43.34 | 48.84 | 34.36 | 1.17× | 1.29× | 15/18 | 15/18 |
| top8 | 67.45 | 65.89 | 56.22 | 1.17× | 1.24× | 11/18 | 12/18 |
| report-Q11-8 | 11.91 | 16.69 | 11.20 | 1.03× | 1.45× | 11/18 | 17/18 |
| report-Q15-8 | 70.37 | 75.43 | 71.68 | 0.98× | 1.03× | 9/18 | 11/18 |

[narrow46-a](narrow46-a.csv) · [narrow46-b](narrow46-b.csv)

