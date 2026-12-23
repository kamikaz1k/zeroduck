### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-dict-group | 3.79 | 5.99 | 3.98 | 0.95× | 1.50× | 4/20 | 20/20 |
| self-many-group | 46.65 | 42.66 | 46.52 | 0.97× | 0.91× | 8/20 | 1/20 |
| self-spread-group | 13.02 | 20.77 | 12.76 | 0.98× | 1.51× | 9/20 | 20/20 |
| self-hot-group | 13.32 | 19.89 | 13.61 | 1.01× | 1.46× | 10/20 | 20/20 |
| Q37 URL ranking | 26.42 | 55.59 | 26.75 | 1.01× | 2.06× | 11/20 | 19/20 |
| large-17-exact | 383.25 | 216.25 | 388.22 | 1.09× | 0.58× | 12/20 | 1/20 |
| large-12-exact | 235.37 | 140.65 | 211.52 | 1.13× | 0.64× | 16/20 | 2/20 |
| large-4-exact | 49.89 | 39.70 | 43.32 | 1.17× | 0.92× | 19/20 | 4/20 |
| equal-snappy-longer-exact | 8.05 | 11.32 | 7.81 | 1.05× | 1.47× | 14/20 | 20/20 |
| equal-snappy-medium-exact | 4.83 | 5.91 | 4.57 | 1.04× | 1.23× | 16/20 | 19/20 |
| equal-snappy-small-exact | 3.87 | 3.95 | 3.80 | 1.00× | 1.06× | 10/20 | 14/20 |
| equal-none-longer-exact | 7.07 | 10.31 | 7.16 | 0.97× | 1.41× | 7/20 | 20/20 |
| equal-none-medium-exact | 4.65 | 5.80 | 4.75 | 0.99× | 1.20× | 10/20 | 18/20 |
| equal-none-border-exact | 4.03 | 4.30 | 3.97 | 1.00× | 1.14× | 10/20 | 16/20 |
| equal-none-small-exact | 3.61 | 3.95 | 3.63 | 1.02× | 1.08× | 11/20 | 16/20 |
| short-collisions-exact | 2.68 | 3.29 | 2.88 | 1.00× | 1.13× | 10/20 | 13/20 |
| short-digits-exact | 2.67 | 3.78 | 2.63 | 1.01× | 1.41× | 12/20 | 20/20 |
| short-be16-exact | 4.85 | 4.28 | 4.83 | 1.02× | 0.86× | 13/20 | 6/20 |
| short-le3-exact | 1.54 | 3.51 | 1.58 | 0.99× | 2.19× | 8/20 | 20/20 |
| short-be2-exact | 1.52 | 3.63 | 1.49 | 1.02× | 2.46× | 11/20 | 20/20 |
| short-variable-exact | 3.62 | 4.14 | 3.73 | 0.99× | 1.13× | 9/20 | 16/20 |
| self-spread-exact | 9.05 | 18.74 | 9.16 | 0.99× | 2.03× | 7/20 | 20/20 |
| self-dict-exact | 2.28 | 5.10 | 2.29 | 0.98× | 2.10× | 7/20 | 20/20 |
| self-many-exact | 29.76 | 37.59 | 27.03 | 1.13× | 1.41× | 16/20 | 18/20 |
| self-hot-exact | 8.65 | 17.54 | 8.65 | 1.00× | 1.98× | 8/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.63 | 1.32 | 1.07× | 4.38× | 12/20 | 20/20 |
| exact-Referer-8 | 111.16 | 157.25 | 110.45 | 1.01× | 1.45× | 11/20 | 20/20 |
| exact-URL-8 | 107.75 | 150.15 | 104.76 | 1.03× | 1.35× | 12/20 | 18/20 |
| exact-Title-8 | 130.15 | 184.50 | 129.95 | 0.99× | 1.42× | 10/20 | 17/20 |
| top8 | 33.31 | 41.93 | 33.55 | 0.99× | 1.25× | 9/20 | 18/20 |
| phrases8 | 29.32 | 37.96 | 27.82 | 1.04× | 1.34× | 17/20 | 20/20 |
| Q5 distinct users | 105.42 | 317.55 | 103.22 | 1.05× | 3.08× | 16/20 | 20/20 |
| report-Q15-100 | 414.85 | 643.08 | 430.90 | 1.02× | 1.57× | 10/20 | 19/20 |
| Q13 phrase ranking | 271.04 | 422.36 | 280.77 | 0.96× | 1.55× | 8/20 | 19/20 |
| Q6 distinct phrases | 249.27 | 406.88 | 240.57 | 1.04× | 1.66× | 14/20 | 20/20 |

[publish48-b](publish48-b.csv)

