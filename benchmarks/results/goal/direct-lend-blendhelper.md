### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 266.13 | 425.28 | 253.90 | 1.08× | 1.61× | 26/40 | 39/40 |
| report-Q9-100 | 234.45 | 450.80 | 203.49 | 1.12× | 2.15× | 32/40 | 39/40 |
| report-Q11-100 | 53.25 | 131.70 | 52.99 | 1.03× | 2.43× | 24/40 | 40/40 |
| report-Q14-100 | 456.82 | 958.65 | 384.89 | 1.14× | 2.47× | 29/40 | 40/40 |
| report-Q15-100 | 378.83 | 622.53 | 348.38 | 1.10× | 1.79× | 26/40 | 40/40 |
| Q5 distinct users | 111.39 | 330.26 | 113.91 | 1.00× | 2.86× | 20/40 | 39/40 |
| Q13 phrase ranking | 285.46 | 476.17 | 279.17 | 1.06× | 1.65× | 24/40 | 39/40 |
| Q37 URL ranking | 29.28 | 61.34 | 28.37 | 1.01× | 2.08× | 23/40 | 40/40 |
| Q38 Title ranking | 13.79 | 36.73 | 13.82 | 1.01× | 2.61× | 22/40 | 40/40 |
| phrases8 | 29.29 | 38.62 | 25.90 | 1.16× | 1.48× | 31/40 | 38/40 |
| exact-URL-8 | 116.63 | 167.58 | 108.52 | 1.07× | 1.50× | 26/40 | 39/40 |
| exact-Title-8 | 124.39 | 178.38 | 112.03 | 1.07× | 1.55× | 33/40 | 39/40 |
| exact-Referer-8 | 113.05 | 162.68 | 111.55 | 1.03× | 1.47× | 24/40 | 34/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.41 | 1.32 | 0.98× | 4.05× | 17/40 | 40/40 |
| exact-SearchPhrase-8 | 29.00 | 37.95 | 26.21 | 1.14× | 1.47× | 34/40 | 38/40 |
| self-many-exact | 31.28 | 40.85 | 32.96 | 0.96× | 1.27× | 16/40 | 36/40 |
| self-hot-exact | 8.79 | 18.51 | 9.58 | 0.93× | 1.86× | 6/40 | 39/40 |
| self-spread-exact | 9.70 | 20.34 | 10.36 | 0.95× | 1.98× | 14/40 | 40/40 |
| self-dict-exact | 2.24 | 5.15 | 2.47 | 0.95× | 2.19× | 12/40 | 40/40 |
| short-variable-exact | 4.13 | 4.70 | 4.11 | 1.02× | 1.13× | 24/40 | 33/40 |
| short-collisions-exact | 2.65 | 3.26 | 2.62 | 1.01× | 1.13× | 22/40 | 30/40 |
| equal-none-border-exact | 4.05 | 5.04 | 4.26 | 1.00× | 1.20× | 19/40 | 37/40 |
| equal-snappy-longer-exact | 7.87 | 11.39 | 8.31 | 0.97× | 1.40× | 18/40 | 38/40 |
| large-4-exact | 55.91 | 40.91 | 52.81 | 1.01× | 0.80× | 23/40 | 6/40 |
| large-17-exact | 372.37 | 202.94 | 329.37 | 1.13× | 0.60× | 31/40 | 1/40 |
| pairs-shuffled | 23.24 | 31.34 | 20.93 | 1.08× | 1.45× | 27/40 | 35/40 |
| pairs-taxi | 171.83 | 97.09 | 163.92 | 1.04× | 0.60× | 24/40 | 2/40 |

[blendhelper48-a](blendhelper48-a.csv) · [blendhelper48-b](blendhelper48-b.csv)

