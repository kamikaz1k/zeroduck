### publish-first versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.25 | 420.46 | 251.65 | 1.00× | 1.60× | 20/40 | 37/40 |
| Q13 phrase ranking | 268.75 | 413.48 | 259.08 | 1.00× | 1.63× | 20/40 | 39/40 |
| report-Q15-100 | 386.28 | 618.00 | 393.71 | 1.01× | 1.61× | 21/40 | 35/40 |
| Q5 distinct users | 104.75 | 314.30 | 102.22 | 1.02× | 3.00× | 23/40 | 40/40 |
| phrases8 | 29.32 | 38.47 | 29.59 | 0.98× | 1.28× | 18/40 | 40/40 |
| top8 | 33.37 | 42.12 | 33.40 | 1.01× | 1.26× | 22/40 | 39/40 |
| exact-Title-8 | 131.04 | 178.96 | 128.09 | 1.01× | 1.41× | 23/40 | 36/40 |
| exact-URL-8 | 108.10 | 152.83 | 113.19 | 0.98× | 1.32× | 18/40 | 37/40 |
| exact-Referer-8 | 112.20 | 157.25 | 120.29 | 0.98× | 1.36× | 15/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.38 | 5.65 | 1.39 | 0.99× | 4.17× | 18/40 | 40/40 |
| self-hot-exact | 9.78 | 22.75 | 11.32 | 0.98× | 2.00× | 15/40 | 40/40 |
| self-many-exact | 31.34 | 40.42 | 31.58 | 1.01× | 1.24× | 22/40 | 37/40 |
| self-dict-exact | 2.35 | 5.10 | 2.28 | 1.03× | 2.13× | 23/40 | 40/40 |
| self-spread-exact | 8.94 | 18.78 | 8.74 | 1.01× | 2.09× | 27/40 | 40/40 |
| short-variable-exact | 3.88 | 4.43 | 4.02 | 0.99× | 1.09× | 18/40 | 31/40 |
| short-be2-exact | 1.70 | 3.87 | 1.67 | 1.02× | 2.35× | 25/40 | 40/40 |
| short-le3-exact | 1.55 | 3.57 | 1.58 | 0.98× | 2.25× | 18/40 | 40/40 |
| short-be16-exact | 4.84 | 4.21 | 4.85 | 0.98× | 0.84× | 17/40 | 6/40 |
| short-digits-exact | 2.67 | 3.85 | 2.61 | 1.00× | 1.44× | 19/40 | 38/40 |
| short-collisions-exact | 2.62 | 3.06 | 2.60 | 1.00× | 1.12× | 20/40 | 34/40 |
| equal-none-small-exact | 3.61 | 3.98 | 3.67 | 0.99× | 1.10× | 19/40 | 28/40 |
| equal-none-border-exact | 3.84 | 4.44 | 3.85 | 0.99× | 1.14× | 18/40 | 35/40 |
| equal-none-medium-exact | 4.72 | 6.07 | 4.71 | 1.00× | 1.30× | 22/40 | 39/40 |
| equal-none-longer-exact | 7.11 | 10.27 | 7.22 | 1.00× | 1.42× | 20/40 | 40/40 |
| equal-snappy-small-exact | 3.89 | 4.08 | 3.83 | 1.02× | 1.08× | 21/40 | 30/40 |
| equal-snappy-medium-exact | 4.72 | 5.74 | 4.86 | 0.96× | 1.14× | 15/40 | 33/40 |
| equal-snappy-longer-exact | 7.60 | 11.11 | 7.69 | 0.99× | 1.47× | 19/40 | 40/40 |
| large-4-exact | 50.91 | 39.70 | 51.19 | 1.01× | 0.80× | 22/40 | 1/40 |
| large-12-exact | 226.20 | 122.08 | 234.63 | 0.99× | 0.54× | 19/40 | 1/40 |
| large-17-exact | 374.48 | 213.85 | 399.71 | 0.98× | 0.52× | 17/40 | 2/40 |
| Q37 URL ranking | 26.86 | 56.75 | 26.86 | 1.00× | 2.11× | 22/40 | 40/40 |
| self-hot-group | 13.54 | 19.43 | 13.36 | 1.01× | 1.48× | 24/40 | 40/40 |
| self-spread-group | 13.45 | 20.86 | 13.45 | 1.01× | 1.54× | 21/40 | 40/40 |
| self-many-group | 45.57 | 42.14 | 45.44 | 1.00× | 0.93× | 21/40 | 7/40 |
| self-dict-group | 3.87 | 6.04 | 3.87 | 0.99× | 1.52× | 17/40 | 40/40 |

[publish48-a](publish48-a.csv) · [publish48-b](publish48-b.csv)

