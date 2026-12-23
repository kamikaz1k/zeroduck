### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.25 | 420.46 | 249.26 | 1.02× | 1.66× | 25/40 | 39/40 |
| Q13 phrase ranking | 268.75 | 413.48 | 264.22 | 0.97× | 1.54× | 17/40 | 39/40 |
| report-Q15-100 | 386.28 | 618.00 | 377.65 | 1.00× | 1.56× | 20/40 | 37/40 |
| Q5 distinct users | 104.75 | 314.30 | 102.70 | 1.02× | 3.02× | 26/40 | 40/40 |
| phrases8 | 29.32 | 38.47 | 27.85 | 1.05× | 1.36× | 35/40 | 40/40 |
| top8 | 33.37 | 42.12 | 34.10 | 0.98× | 1.24× | 14/40 | 36/40 |
| exact-Title-8 | 131.04 | 178.96 | 128.87 | 1.00× | 1.39× | 20/40 | 33/40 |
| exact-URL-8 | 108.10 | 152.83 | 106.29 | 1.03× | 1.38× | 26/40 | 38/40 |
| exact-Referer-8 | 112.20 | 157.25 | 109.34 | 1.03× | 1.42× | 26/40 | 39/40 |
| exact-MobilePhoneModel-8 | 1.38 | 5.65 | 1.33 | 1.01× | 4.19× | 22/40 | 40/40 |
| self-hot-exact | 9.78 | 22.75 | 11.64 | 0.98× | 2.02× | 14/40 | 39/40 |
| self-many-exact | 31.34 | 40.42 | 28.69 | 1.14× | 1.44× | 33/40 | 38/40 |
| self-dict-exact | 2.35 | 5.10 | 2.35 | 1.01× | 2.08× | 20/40 | 40/40 |
| self-spread-exact | 8.94 | 18.78 | 9.16 | 0.99× | 2.01× | 14/40 | 40/40 |
| short-variable-exact | 3.88 | 4.43 | 3.91 | 0.95× | 1.10× | 16/40 | 30/40 |
| short-be2-exact | 1.70 | 3.87 | 1.59 | 1.04× | 2.46× | 25/40 | 40/40 |
| short-le3-exact | 1.55 | 3.57 | 1.56 | 1.02× | 2.33× | 22/40 | 40/40 |
| short-be16-exact | 4.84 | 4.21 | 4.73 | 1.02× | 0.87× | 25/40 | 7/40 |
| short-digits-exact | 2.67 | 3.85 | 2.67 | 0.99× | 1.44× | 18/40 | 40/40 |
| short-collisions-exact | 2.62 | 3.06 | 2.59 | 1.01× | 1.16× | 22/40 | 33/40 |
| equal-none-small-exact | 3.61 | 3.98 | 3.67 | 0.99× | 1.09× | 16/40 | 31/40 |
| equal-none-border-exact | 3.84 | 4.44 | 3.91 | 0.98× | 1.16× | 17/40 | 36/40 |
| equal-none-medium-exact | 4.72 | 6.07 | 4.81 | 0.99× | 1.27× | 20/40 | 34/40 |
| equal-none-longer-exact | 7.11 | 10.27 | 7.13 | 1.00× | 1.44× | 21/40 | 40/40 |
| equal-snappy-small-exact | 3.89 | 4.08 | 3.79 | 0.99× | 1.06× | 19/40 | 29/40 |
| equal-snappy-medium-exact | 4.72 | 5.74 | 4.62 | 1.02× | 1.20× | 24/40 | 38/40 |
| equal-snappy-longer-exact | 7.60 | 11.11 | 7.56 | 1.01× | 1.45× | 21/40 | 39/40 |
| large-4-exact | 50.91 | 39.70 | 43.30 | 1.20× | 0.91× | 39/40 | 8/40 |
| large-12-exact | 226.20 | 122.08 | 197.71 | 1.15× | 0.63× | 32/40 | 2/40 |
| large-17-exact | 374.48 | 213.85 | 341.32 | 1.10× | 0.59× | 28/40 | 2/40 |
| Q37 URL ranking | 26.86 | 56.75 | 26.94 | 1.01× | 2.07× | 22/40 | 39/40 |
| self-hot-group | 13.54 | 19.43 | 13.53 | 1.00× | 1.45× | 21/40 | 40/40 |
| self-spread-group | 13.45 | 20.86 | 13.16 | 0.98× | 1.49× | 18/40 | 40/40 |
| self-many-group | 45.57 | 42.14 | 46.18 | 0.98× | 0.91× | 17/40 | 6/40 |
| self-dict-group | 3.87 | 6.04 | 4.02 | 0.97× | 1.49× | 14/40 | 40/40 |

[publish48-a](publish48-a.csv) · [publish48-b](publish48-b.csv)

