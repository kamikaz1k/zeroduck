### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 277.39 | 427.10 | 274.88 | 1.01× | 1.62× | 11/20 | 19/20 |
| Q13 phrase ranking | 275.98 | 456.35 | 271.64 | 1.04× | 1.71× | 12/20 | 20/20 |
| report-Q15-100 | 384.46 | 618.30 | 392.76 | 1.00× | 1.59× | 10/20 | 18/20 |
| Q5 distinct users | 104.48 | 309.06 | 107.34 | 0.99× | 2.92× | 9/20 | 20/20 |
| phrases8 | 29.16 | 37.86 | 28.01 | 1.06× | 1.36× | 19/20 | 20/20 |
| top8 | 33.68 | 43.21 | 33.02 | 0.99× | 1.26× | 7/20 | 18/20 |
| exact-Title-8 | 122.80 | 168.33 | 114.79 | 1.05× | 1.46× | 15/20 | 18/20 |
| exact-URL-8 | 119.28 | 156.62 | 106.80 | 1.08× | 1.42× | 15/20 | 15/20 |
| exact-Referer-8 | 132.77 | 169.97 | 123.93 | 1.04× | 1.46× | 13/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.52 | 6.35 | 1.58 | 0.99× | 4.30× | 9/20 | 20/20 |
| self-hot-exact | 8.73 | 18.64 | 8.89 | 0.99× | 2.06× | 8/20 | 20/20 |
| self-many-exact | 35.81 | 43.02 | 31.40 | 1.05× | 1.32× | 11/20 | 18/20 |
| self-dict-exact | 2.25 | 5.05 | 2.26 | 0.99× | 2.22× | 9/20 | 20/20 |
| self-spread-exact | 10.27 | 22.63 | 9.60 | 1.00× | 2.07× | 11/20 | 20/20 |
| short-variable-exact | 4.80 | 5.30 | 4.88 | 1.00× | 1.12× | 10/20 | 13/20 |
| short-be2-exact | 1.49 | 3.67 | 1.52 | 1.01× | 2.43× | 12/20 | 20/20 |
| short-le3-exact | 1.96 | 4.30 | 1.92 | 0.97× | 2.26× | 9/20 | 20/20 |
| short-be16-exact | 7.48 | 5.85 | 6.62 | 1.04× | 0.88× | 11/20 | 7/20 |
| short-digits-exact | 3.13 | 4.60 | 3.12 | 0.98× | 1.44× | 7/20 | 19/20 |
| short-collisions-exact | 3.51 | 3.46 | 3.57 | 0.94× | 1.00× | 8/20 | 12/20 |
| equal-none-small-exact | 4.01 | 4.04 | 3.84 | 1.08× | 1.10× | 13/20 | 14/20 |
| equal-none-border-exact | 4.32 | 4.86 | 4.26 | 1.04× | 1.10× | 12/20 | 16/20 |
| equal-none-medium-exact | 5.68 | 7.11 | 5.22 | 1.09× | 1.29× | 12/20 | 18/20 |
| equal-none-longer-exact | 6.98 | 10.77 | 6.98 | 1.00× | 1.50× | 9/20 | 20/20 |
| equal-snappy-small-exact | 3.75 | 3.95 | 3.73 | 1.03× | 1.06× | 11/20 | 15/20 |
| equal-snappy-medium-exact | 4.51 | 5.69 | 4.69 | 0.99× | 1.25× | 9/20 | 19/20 |
| equal-snappy-longer-exact | 7.28 | 10.27 | 7.32 | 0.99× | 1.42× | 8/20 | 20/20 |
| large-4-exact | 56.80 | 43.81 | 57.47 | 1.03× | 0.80× | 11/20 | 3/20 |
| large-12-exact | 229.40 | 127.11 | 218.40 | 1.05× | 0.56× | 12/20 | 2/20 |
| large-17-exact | 358.75 | 191.96 | 358.88 | 1.02× | 0.54× | 12/20 | 0/20 |
| Q37 URL ranking | 27.95 | 60.26 | 28.49 | 0.98× | 2.16× | 10/20 | 19/20 |

[presence48-a](presence48-a.csv)

