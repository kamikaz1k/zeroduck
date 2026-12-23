### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 266.13 | 425.28 | 254.17 | 1.06× | 1.64× | 26/40 | 39/40 |
| report-Q9-100 | 234.45 | 450.80 | 218.14 | 1.08× | 2.04× | 27/40 | 40/40 |
| report-Q11-100 | 53.25 | 131.70 | 54.61 | 0.98× | 2.46× | 16/40 | 39/40 |
| report-Q14-100 | 456.82 | 958.65 | 399.36 | 1.07× | 2.51× | 29/40 | 40/40 |
| report-Q15-100 | 378.83 | 622.53 | 368.85 | 1.03× | 1.69× | 23/40 | 37/40 |
| Q5 distinct users | 111.39 | 330.26 | 120.43 | 0.98× | 2.83× | 16/40 | 39/40 |
| Q13 phrase ranking | 285.46 | 476.17 | 270.85 | 1.04× | 1.63× | 22/40 | 36/40 |
| Q37 URL ranking | 29.28 | 61.34 | 29.02 | 1.02× | 2.09× | 24/40 | 40/40 |
| Q38 Title ranking | 13.79 | 36.73 | 13.84 | 0.99× | 2.60× | 18/40 | 40/40 |
| phrases8 | 29.29 | 38.62 | 29.98 | 0.98× | 1.28× | 18/40 | 39/40 |
| exact-URL-8 | 116.63 | 167.58 | 117.60 | 0.99× | 1.40× | 18/40 | 35/40 |
| exact-Title-8 | 124.39 | 178.38 | 130.30 | 0.97× | 1.38× | 17/40 | 39/40 |
| exact-Referer-8 | 113.05 | 162.68 | 121.36 | 0.96× | 1.34× | 12/40 | 37/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.41 | 1.31 | 1.00× | 4.06× | 20/40 | 40/40 |
| exact-SearchPhrase-8 | 29.00 | 37.95 | 29.35 | 0.99× | 1.28× | 18/40 | 38/40 |
| self-many-exact | 31.28 | 40.85 | 34.46 | 0.98× | 1.20× | 15/40 | 36/40 |
| self-hot-exact | 8.79 | 18.51 | 9.51 | 0.93× | 1.86× | 3/40 | 37/40 |
| self-spread-exact | 9.70 | 20.34 | 10.56 | 0.95× | 1.94× | 13/40 | 40/40 |
| self-dict-exact | 2.24 | 5.15 | 2.24 | 1.00× | 2.23× | 20/40 | 40/40 |
| short-variable-exact | 4.13 | 4.70 | 4.03 | 1.05× | 1.17× | 27/40 | 33/40 |
| short-collisions-exact | 2.65 | 3.26 | 2.67 | 1.02× | 1.20× | 23/40 | 32/40 |
| equal-none-border-exact | 4.05 | 5.04 | 4.66 | 0.94× | 1.09× | 12/40 | 23/40 |
| equal-snappy-longer-exact | 7.87 | 11.39 | 8.31 | 1.02× | 1.37× | 23/40 | 37/40 |
| large-4-exact | 55.91 | 40.91 | 54.69 | 1.00× | 0.78× | 20/40 | 6/40 |
| large-17-exact | 372.37 | 202.94 | 321.88 | 1.16× | 0.59× | 33/40 | 1/40 |
| pairs-shuffled | 23.24 | 31.34 | 21.59 | 1.05× | 1.43× | 26/40 | 34/40 |
| pairs-taxi | 171.83 | 97.09 | 169.00 | 1.00× | 0.58× | 20/40 | 0/40 |

[blendhelper48-a](blendhelper48-a.csv) · [blendhelper48-b](blendhelper48-b.csv)

