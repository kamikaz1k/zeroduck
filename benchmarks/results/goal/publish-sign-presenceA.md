### publish-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 277.39 | 427.10 | 257.79 | 1.09× | 1.70× | 14/20 | 19/20 |
| Q13 phrase ranking | 275.98 | 456.35 | 293.06 | 0.98× | 1.53× | 10/20 | 19/20 |
| report-Q15-100 | 384.46 | 618.30 | 375.11 | 1.05× | 1.61× | 12/20 | 19/20 |
| Q5 distinct users | 104.48 | 309.06 | 104.94 | 0.98× | 2.92× | 8/20 | 20/20 |
| phrases8 | 29.16 | 37.86 | 27.86 | 1.05× | 1.34× | 16/20 | 20/20 |
| top8 | 33.68 | 43.21 | 33.58 | 0.99× | 1.27× | 7/20 | 19/20 |
| exact-Title-8 | 122.80 | 168.33 | 116.01 | 1.04× | 1.43× | 14/20 | 18/20 |
| exact-URL-8 | 119.28 | 156.62 | 112.34 | 1.09× | 1.45× | 14/20 | 19/20 |
| exact-Referer-8 | 132.77 | 169.97 | 114.36 | 1.02× | 1.43× | 12/20 | 16/20 |
| exact-MobilePhoneModel-8 | 1.52 | 6.35 | 1.62 | 0.95× | 4.03× | 9/20 | 20/20 |
| self-hot-exact | 8.73 | 18.64 | 8.73 | 1.00× | 2.06× | 11/20 | 20/20 |
| self-many-exact | 35.81 | 43.02 | 32.04 | 1.06× | 1.38× | 12/20 | 16/20 |
| self-dict-exact | 2.25 | 5.05 | 2.19 | 1.02× | 2.32× | 10/20 | 20/20 |
| self-spread-exact | 10.27 | 22.63 | 10.57 | 0.99× | 2.03× | 9/20 | 20/20 |
| short-variable-exact | 4.80 | 5.30 | 4.84 | 0.96× | 1.12× | 9/20 | 13/20 |
| short-be2-exact | 1.49 | 3.67 | 1.53 | 0.96× | 2.41× | 7/20 | 20/20 |
| short-le3-exact | 1.96 | 4.30 | 1.98 | 0.99× | 2.23× | 10/20 | 20/20 |
| short-be16-exact | 7.48 | 5.85 | 8.50 | 0.72× | 0.67× | 7/20 | 4/20 |
| short-digits-exact | 3.13 | 4.60 | 3.16 | 0.97× | 1.44× | 8/20 | 19/20 |
| short-collisions-exact | 3.51 | 3.46 | 3.72 | 1.03× | 1.08× | 12/20 | 13/20 |
| equal-none-small-exact | 4.01 | 4.04 | 4.11 | 1.07× | 1.03× | 11/20 | 12/20 |
| equal-none-border-exact | 4.32 | 4.86 | 4.25 | 0.99× | 1.13× | 9/20 | 18/20 |
| equal-none-medium-exact | 5.68 | 7.11 | 5.62 | 1.00× | 1.25× | 11/20 | 16/20 |
| equal-none-longer-exact | 6.98 | 10.77 | 7.25 | 0.97× | 1.49× | 8/20 | 20/20 |
| equal-snappy-small-exact | 3.75 | 3.95 | 3.68 | 1.01× | 1.07× | 11/20 | 14/20 |
| equal-snappy-medium-exact | 4.51 | 5.69 | 4.44 | 1.02× | 1.31× | 13/20 | 20/20 |
| equal-snappy-longer-exact | 7.28 | 10.27 | 7.17 | 1.02× | 1.42× | 12/20 | 20/20 |
| large-4-exact | 56.80 | 43.81 | 62.62 | 0.96× | 0.81× | 9/20 | 2/20 |
| large-12-exact | 229.40 | 127.11 | 229.52 | 0.98× | 0.55× | 9/20 | 1/20 |
| large-17-exact | 358.75 | 191.96 | 358.50 | 1.00× | 0.53× | 10/20 | 0/20 |
| Q37 URL ranking | 27.95 | 60.26 | 28.23 | 0.99× | 2.13× | 10/20 | 20/20 |

[presence48-a](presence48-a.csv)

