### gate-narrow versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-be2-group | 3.82 | 5.26 | 3.65 | 1.02× | 1.43× | 6/9 | 9/9 |
| short-le2-exact | 2.95 | 5.91 | 2.54 | 1.34× | 2.41× | 7/9 | 9/9 |
| short-be3-exact | 3.08 | 5.73 | 3.02 | 1.15× | 1.90× | 6/9 | 8/9 |
| short-le3-group | 6.84 | 4.75 | 3.42 | 2.11× | 1.42× | 9/9 | 9/9 |
| short-single-group | 2.50 | 4.68 | 2.61 | 1.06× | 1.89× | 5/9 | 9/9 |
| short-letters-group | 3.58 | 4.59 | 3.41 | 1.05× | 1.36× | 6/9 | 9/9 |
| short-variable-group | 6.10 | 5.99 | 5.93 | 0.97× | 0.98× | 3/9 | 4/9 |
| short-utf8-exact | 2.73 | 4.16 | 2.94 | 0.98× | 1.45× | 2/9 | 7/9 |
| short-digits-group | 4.59 | 4.79 | 4.57 | 0.95× | 0.99× | 3/9 | 4/9 |
| short-be5-group | 3.90 | 4.78 | 3.62 | 1.08× | 1.32× | 6/9 | 8/9 |
| short-le7-exact | 6.01 | 4.75 | 5.69 | 0.97× | 0.82× | 3/9 | 0/9 |
| self-spread-group | 15.86 | 21.72 | 16.00 | 0.99× | 1.40× | 4/9 | 8/9 |
| mix-long | 19.05 | 19.00 | 21.43 | 0.94× | 0.95× | 4/9 | 3/9 |
| mix-dense | 12.23 | 6.07 | 12.04 | 1.00× | 0.49× | 5/9 | 0/9 |
| mix-high | 31.88 | 13.75 | 21.92 | 1.04× | 0.61× | 5/9 | 1/9 |
| mix-many | 25.13 | 13.71 | 21.27 | 1.03× | 0.64× | 5/9 | 0/9 |
| exact-MobilePhoneModel-8 | 1.73 | 6.10 | 1.68 | 1.05× | 4.19× | 7/9 | 9/9 |
| exact-Title-8 | 260.41 | 255.36 | 272.25 | 0.86× | 1.34× | 2/9 | 6/9 |
| phrases8 | 36.41 | 46.71 | 31.94 | 1.09× | 1.29× | 8/9 | 8/9 |
| top8 | 138.10 | 64.70 | 43.65 | 1.32× | 1.22× | 7/9 | 6/9 |
| report-Q11-8 | 11.52 | 16.83 | 11.82 | 1.00× | 1.45× | 4/9 | 9/9 |
| report-Q15-8 | 67.83 | 69.08 | 62.74 | 0.96× | 1.05× | 4/9 | 7/9 |

[narrow46-a](narrow46-a.csv)

