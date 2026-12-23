### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 176.30 | 101.83 | 186.34 | 0.98× | 0.58× | 7/20 | 0/20 |
| pairs-shuffled | 23.90 | 32.23 | 24.02 | 1.04× | 1.44× | 13/20 | 17/20 |
| large-17-exact | 372.37 | 197.04 | 314.75 | 1.18× | 0.57× | 17/20 | 0/20 |
| large-4-exact | 54.62 | 40.03 | 53.44 | 0.99× | 0.79× | 9/20 | 2/20 |
| equal-snappy-longer-exact | 7.44 | 10.94 | 7.41 | 1.02× | 1.43× | 13/20 | 19/20 |
| equal-none-border-exact | 4.12 | 5.03 | 4.94 | 0.93× | 1.02× | 7/20 | 10/20 |
| short-collisions-exact | 2.55 | 3.18 | 2.48 | 1.03× | 1.20× | 13/20 | 19/20 |
| short-variable-exact | 4.03 | 4.39 | 3.75 | 1.05× | 1.17× | 14/20 | 18/20 |
| self-dict-exact | 2.21 | 5.01 | 2.18 | 1.00× | 2.23× | 10/20 | 20/20 |
| self-spread-exact | 9.97 | 20.39 | 10.37 | 0.96× | 1.95× | 8/20 | 20/20 |
| self-hot-exact | 10.05 | 20.44 | 11.94 | 0.93× | 1.93× | 3/20 | 17/20 |
| self-many-exact | 33.01 | 42.30 | 34.57 | 0.99× | 1.21× | 9/20 | 18/20 |
| exact-SearchPhrase-8 | 29.06 | 37.95 | 29.14 | 1.00× | 1.29× | 10/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.32 | 5.32 | 1.31 | 1.00× | 4.01× | 10/20 | 20/20 |
| exact-Referer-8 | 113.05 | 161.57 | 124.93 | 0.93× | 1.34× | 5/20 | 19/20 |
| exact-Title-8 | 122.89 | 173.74 | 123.95 | 0.98× | 1.35× | 9/20 | 20/20 |
| exact-URL-8 | 117.67 | 173.24 | 117.68 | 0.99× | 1.42× | 9/20 | 19/20 |
| phrases8 | 29.56 | 38.84 | 29.77 | 0.99× | 1.28× | 9/20 | 20/20 |
| Q38 Title ranking | 15.84 | 40.18 | 16.20 | 0.98× | 2.52× | 8/20 | 20/20 |
| Q37 URL ranking | 30.43 | 60.15 | 29.20 | 1.02× | 2.04× | 12/20 | 20/20 |
| Q13 phrase ranking | 270.97 | 476.63 | 272.78 | 1.00× | 1.63× | 10/20 | 18/20 |
| Q5 distinct users | 119.44 | 341.47 | 134.78 | 0.98× | 2.80× | 8/20 | 19/20 |
| report-Q15-100 | 399.29 | 600.57 | 368.85 | 1.03× | 1.63× | 13/20 | 19/20 |
| report-Q14-100 | 435.13 | 920.48 | 409.49 | 1.04× | 2.30× | 14/20 | 20/20 |
| report-Q11-100 | 53.98 | 129.94 | 57.83 | 0.99× | 2.53× | 9/20 | 20/20 |
| report-Q9-100 | 221.62 | 429.19 | 215.97 | 1.08× | 2.04× | 13/20 | 20/20 |
| Q6 distinct phrases | 280.81 | 420.53 | 257.74 | 1.10× | 1.66× | 14/20 | 19/20 |

[blendhelper48-b](blendhelper48-b.csv)

