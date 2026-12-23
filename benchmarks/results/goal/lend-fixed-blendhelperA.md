### lend-fixed versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.36 | 429.35 | 247.59 | 1.00× | 1.58× | 10/20 | 18/20 |
| report-Q9-100 | 250.06 | 469.92 | 235.61 | 1.02× | 2.06× | 10/20 | 19/20 |
| report-Q11-100 | 53.22 | 133.21 | 52.67 | 0.99× | 2.40× | 9/20 | 20/20 |
| report-Q14-100 | 488.18 | 1012.46 | 442.57 | 1.03× | 2.32× | 11/20 | 20/20 |
| report-Q15-100 | 367.87 | 642.00 | 379.28 | 0.99× | 1.71× | 10/20 | 20/20 |
| Q5 distinct users | 104.83 | 323.15 | 114.26 | 0.94× | 2.79× | 4/20 | 20/20 |
| Q13 phrase ranking | 292.71 | 476.17 | 304.87 | 0.96× | 1.61× | 9/20 | 20/20 |
| Q37 URL ranking | 28.09 | 63.07 | 27.49 | 1.00× | 2.17× | 10/20 | 20/20 |
| Q38 Title ranking | 12.93 | 34.55 | 13.13 | 0.99× | 2.57× | 9/20 | 20/20 |
| phrases8 | 29.06 | 38.56 | 25.79 | 1.17× | 1.50× | 19/20 | 20/20 |
| exact-URL-8 | 112.07 | 165.23 | 110.72 | 1.04× | 1.48× | 12/20 | 18/20 |
| exact-Title-8 | 128.42 | 194.63 | 112.30 | 1.10× | 1.63× | 18/20 | 20/20 |
| exact-Referer-8 | 113.03 | 165.90 | 111.50 | 1.08× | 1.50× | 13/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.29 | 5.50 | 1.36 | 0.96× | 4.11× | 7/20 | 20/20 |
| exact-SearchPhrase-8 | 28.89 | 38.58 | 26.27 | 1.12× | 1.45× | 15/20 | 20/20 |
| self-many-exact | 29.76 | 40.03 | 29.82 | 1.01× | 1.33× | 10/20 | 19/20 |
| self-hot-exact | 8.71 | 17.20 | 8.71 | 1.00× | 1.97× | 9/20 | 20/20 |
| self-spread-exact | 9.23 | 19.96 | 9.52 | 1.02× | 2.11× | 12/20 | 20/20 |
| self-dict-exact | 2.28 | 5.21 | 2.21 | 1.01× | 2.26× | 11/20 | 20/20 |
| short-variable-exact | 4.94 | 5.80 | 5.25 | 0.98× | 1.08× | 9/20 | 12/20 |
| short-collisions-exact | 3.09 | 3.34 | 2.66 | 1.05× | 1.25× | 14/20 | 17/20 |
| equal-none-border-exact | 4.05 | 5.08 | 4.22 | 0.97× | 1.17× | 9/20 | 14/20 |
| equal-snappy-longer-exact | 10.01 | 14.46 | 10.51 | 0.96× | 1.37× | 8/20 | 17/20 |
| large-4-exact | 56.52 | 42.43 | 55.72 | 1.01× | 0.78× | 11/20 | 1/20 |
| large-17-exact | 366.87 | 205.79 | 354.63 | 1.02× | 0.53× | 13/20 | 1/20 |
| pairs-shuffled | 22.55 | 31.24 | 22.64 | 0.98× | 1.32× | 9/20 | 19/20 |
| pairs-taxi | 170.75 | 95.37 | 174.06 | 1.00× | 0.54× | 11/20 | 1/20 |

[blendhelper48-a](blendhelper48-a.csv)

