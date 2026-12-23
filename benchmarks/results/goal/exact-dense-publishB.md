### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-dict-group | 3.79 | 5.99 | 3.90 | 0.97× | 1.53× | 8/20 | 20/20 |
| self-many-group | 46.65 | 42.66 | 45.75 | 0.99× | 0.92× | 9/20 | 3/20 |
| self-spread-group | 13.02 | 20.77 | 13.58 | 0.99× | 1.52× | 8/20 | 20/20 |
| self-hot-group | 13.32 | 19.89 | 13.52 | 0.98× | 1.44× | 6/20 | 20/20 |
| Q37 URL ranking | 26.42 | 55.59 | 27.95 | 0.98× | 2.02× | 6/20 | 20/20 |
| large-17-exact | 383.25 | 216.25 | 393.44 | 1.03× | 0.55× | 11/20 | 1/20 |
| large-12-exact | 235.37 | 140.65 | 218.44 | 1.10× | 0.62× | 15/20 | 2/20 |
| large-4-exact | 49.89 | 39.70 | 44.70 | 1.10× | 0.89× | 19/20 | 3/20 |
| equal-snappy-longer-exact | 8.05 | 11.32 | 7.63 | 1.05× | 1.50× | 16/20 | 20/20 |
| equal-snappy-medium-exact | 4.83 | 5.91 | 4.68 | 1.02× | 1.22× | 12/20 | 18/20 |
| equal-snappy-small-exact | 3.87 | 3.95 | 3.95 | 1.00× | 1.05× | 10/20 | 13/20 |
| equal-none-longer-exact | 7.07 | 10.31 | 7.01 | 1.00× | 1.45× | 10/20 | 19/20 |
| equal-none-medium-exact | 4.65 | 5.80 | 4.77 | 1.01× | 1.28× | 12/20 | 18/20 |
| equal-none-border-exact | 4.03 | 4.30 | 3.82 | 1.03× | 1.16× | 11/20 | 18/20 |
| equal-none-small-exact | 3.61 | 3.95 | 3.77 | 0.98× | 1.05× | 9/20 | 12/20 |
| short-collisions-exact | 2.68 | 3.29 | 3.46 | 0.99× | 1.11× | 10/20 | 13/20 |
| short-digits-exact | 2.67 | 3.78 | 2.55 | 1.05× | 1.48× | 12/20 | 18/20 |
| short-be16-exact | 4.85 | 4.28 | 4.86 | 1.01× | 0.88× | 13/20 | 7/20 |
| short-le3-exact | 1.54 | 3.51 | 1.53 | 1.00× | 2.28× | 11/20 | 20/20 |
| short-be2-exact | 1.52 | 3.63 | 1.47 | 1.00× | 2.47× | 10/20 | 20/20 |
| short-variable-exact | 3.62 | 4.14 | 3.63 | 0.99× | 1.11× | 8/20 | 17/20 |
| self-spread-exact | 9.05 | 18.74 | 8.99 | 1.00× | 2.05× | 10/20 | 20/20 |
| self-dict-exact | 2.28 | 5.10 | 2.18 | 1.00× | 2.30× | 10/20 | 20/20 |
| self-many-exact | 29.76 | 37.59 | 27.54 | 1.13× | 1.39× | 16/20 | 18/20 |
| self-hot-exact | 8.65 | 17.54 | 8.64 | 1.00× | 1.99× | 10/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.63 | 1.37 | 1.02× | 4.19× | 11/20 | 20/20 |
| exact-Referer-8 | 111.16 | 157.25 | 108.46 | 1.02× | 1.40× | 14/20 | 16/20 |
| exact-URL-8 | 107.75 | 150.15 | 116.18 | 0.98× | 1.36× | 8/20 | 19/20 |
| exact-Title-8 | 130.15 | 184.50 | 124.88 | 1.02× | 1.46× | 11/20 | 19/20 |
| top8 | 33.31 | 41.93 | 33.04 | 1.00× | 1.27× | 11/20 | 19/20 |
| phrases8 | 29.32 | 37.96 | 28.13 | 1.04× | 1.33× | 16/20 | 18/20 |
| Q5 distinct users | 105.42 | 317.55 | 106.65 | 0.99× | 2.92× | 6/20 | 20/20 |
| report-Q15-100 | 414.85 | 643.08 | 392.62 | 1.02× | 1.67× | 11/20 | 19/20 |
| Q13 phrase ranking | 271.04 | 422.36 | 254.48 | 1.08× | 1.65× | 15/20 | 20/20 |
| Q6 distinct phrases | 249.27 | 406.88 | 235.20 | 1.08× | 1.66× | 15/20 | 20/20 |

[publish48-b](publish48-b.csv)

