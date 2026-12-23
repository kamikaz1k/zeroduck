### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.25 | 420.46 | 236.76 | 1.04× | 1.66× | 26/40 | 40/40 |
| Q13 phrase ranking | 268.75 | 413.48 | 256.83 | 1.02× | 1.59× | 23/40 | 38/40 |
| report-Q15-100 | 386.28 | 618.00 | 379.05 | 0.99× | 1.61× | 17/40 | 38/40 |
| Q5 distinct users | 104.75 | 314.30 | 105.01 | 0.99× | 2.92× | 15/40 | 40/40 |
| phrases8 | 29.32 | 38.47 | 28.20 | 1.04× | 1.33× | 31/40 | 38/40 |
| top8 | 33.37 | 42.12 | 33.71 | 0.99× | 1.27× | 18/40 | 38/40 |
| exact-Title-8 | 131.04 | 178.96 | 125.58 | 1.03× | 1.44× | 23/40 | 37/40 |
| exact-URL-8 | 108.10 | 152.83 | 111.03 | 1.01× | 1.36× | 22/40 | 39/40 |
| exact-Referer-8 | 112.20 | 157.25 | 107.52 | 1.03× | 1.40× | 28/40 | 34/40 |
| exact-MobilePhoneModel-8 | 1.38 | 5.65 | 1.41 | 0.97× | 4.07× | 18/40 | 40/40 |
| self-hot-exact | 9.78 | 22.75 | 10.37 | 0.99× | 2.01× | 19/40 | 40/40 |
| self-many-exact | 31.34 | 40.42 | 28.36 | 1.13× | 1.39× | 32/40 | 36/40 |
| self-dict-exact | 2.35 | 5.10 | 2.28 | 1.00× | 2.18× | 19/40 | 40/40 |
| self-spread-exact | 8.94 | 18.78 | 8.92 | 1.01× | 2.05× | 23/40 | 40/40 |
| short-variable-exact | 3.88 | 4.43 | 3.81 | 0.98× | 1.13× | 17/40 | 32/40 |
| short-be2-exact | 1.70 | 3.87 | 1.61 | 1.01× | 2.41× | 21/40 | 40/40 |
| short-le3-exact | 1.55 | 3.57 | 1.55 | 1.00× | 2.31× | 21/40 | 40/40 |
| short-be16-exact | 4.84 | 4.21 | 4.86 | 1.01× | 0.86× | 23/40 | 10/40 |
| short-digits-exact | 2.67 | 3.85 | 2.71 | 1.01× | 1.46× | 21/40 | 38/40 |
| short-collisions-exact | 2.62 | 3.06 | 2.62 | 1.01× | 1.14× | 23/40 | 31/40 |
| equal-none-small-exact | 3.61 | 3.98 | 3.75 | 0.98× | 1.05× | 17/40 | 27/40 |
| equal-none-border-exact | 3.84 | 4.44 | 3.85 | 0.99× | 1.16× | 18/40 | 36/40 |
| equal-none-medium-exact | 4.72 | 6.07 | 4.78 | 1.01× | 1.28× | 23/40 | 36/40 |
| equal-none-longer-exact | 7.11 | 10.27 | 7.01 | 1.00× | 1.45× | 19/40 | 39/40 |
| equal-snappy-small-exact | 3.89 | 4.08 | 3.84 | 1.01× | 1.07× | 22/40 | 30/40 |
| equal-snappy-medium-exact | 4.72 | 5.74 | 4.62 | 1.00× | 1.17× | 20/40 | 38/40 |
| equal-snappy-longer-exact | 7.60 | 11.11 | 7.56 | 1.02× | 1.46× | 24/40 | 40/40 |
| large-4-exact | 50.91 | 39.70 | 46.41 | 1.11× | 0.87× | 37/40 | 7/40 |
| large-12-exact | 226.20 | 122.08 | 208.67 | 1.08× | 0.59× | 28/40 | 2/40 |
| large-17-exact | 374.48 | 213.85 | 362.87 | 1.06× | 0.57× | 25/40 | 2/40 |
| Q37 URL ranking | 26.86 | 56.75 | 27.26 | 0.99× | 2.04× | 16/40 | 40/40 |
| self-hot-group | 13.54 | 19.43 | 13.52 | 0.98× | 1.43× | 12/40 | 40/40 |
| self-spread-group | 13.45 | 20.86 | 13.92 | 0.98× | 1.51× | 14/40 | 40/40 |
| self-many-group | 45.57 | 42.14 | 45.41 | 1.00× | 0.93× | 21/40 | 7/40 |
| self-dict-group | 3.87 | 6.04 | 3.91 | 0.98× | 1.52× | 18/40 | 40/40 |

[publish48-a](publish48-a.csv) · [publish48-b](publish48-b.csv)

