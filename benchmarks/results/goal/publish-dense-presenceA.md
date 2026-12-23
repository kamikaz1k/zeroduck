### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 277.39 | 427.10 | 251.62 | 1.08× | 1.68× | 13/20 | 18/20 |
| Q13 phrase ranking | 275.98 | 456.35 | 271.59 | 0.98× | 1.63× | 9/20 | 20/20 |
| report-Q15-100 | 384.46 | 618.30 | 373.21 | 1.03× | 1.66× | 12/20 | 20/20 |
| Q5 distinct users | 104.48 | 309.06 | 105.03 | 1.01× | 2.96× | 11/20 | 20/20 |
| phrases8 | 29.16 | 37.86 | 27.98 | 1.06× | 1.35× | 15/20 | 18/20 |
| top8 | 33.68 | 43.21 | 33.22 | 1.00× | 1.26× | 9/20 | 20/20 |
| exact-Title-8 | 122.80 | 168.33 | 119.53 | 1.01× | 1.37× | 10/20 | 18/20 |
| exact-URL-8 | 119.28 | 156.62 | 108.22 | 1.08× | 1.43× | 14/20 | 17/20 |
| exact-Referer-8 | 132.77 | 169.97 | 121.13 | 1.01× | 1.33× | 10/20 | 17/20 |
| exact-MobilePhoneModel-8 | 1.52 | 6.35 | 1.59 | 0.96× | 4.11× | 8/20 | 20/20 |
| self-hot-exact | 8.73 | 18.64 | 8.73 | 1.00× | 2.09× | 9/20 | 20/20 |
| self-many-exact | 35.81 | 43.02 | 30.75 | 1.18× | 1.45× | 14/20 | 18/20 |
| self-dict-exact | 2.25 | 5.05 | 2.28 | 0.96× | 2.19× | 8/20 | 20/20 |
| self-spread-exact | 10.27 | 22.63 | 9.77 | 1.01× | 1.99× | 11/20 | 20/20 |
| short-variable-exact | 4.80 | 5.30 | 4.55 | 1.02× | 1.23× | 10/20 | 16/20 |
| short-be2-exact | 1.49 | 3.67 | 1.45 | 1.02× | 2.56× | 12/20 | 20/20 |
| short-le3-exact | 1.96 | 4.30 | 1.94 | 1.04× | 2.34× | 13/20 | 20/20 |
| short-be16-exact | 7.48 | 5.85 | 6.90 | 0.93× | 0.79× | 9/20 | 5/20 |
| short-digits-exact | 3.13 | 4.60 | 3.00 | 0.99× | 1.45× | 9/20 | 19/20 |
| short-collisions-exact | 3.51 | 3.46 | 3.42 | 1.06× | 1.14× | 17/20 | 15/20 |
| equal-none-small-exact | 4.01 | 4.04 | 3.80 | 1.06× | 1.03× | 14/20 | 15/20 |
| equal-none-border-exact | 4.32 | 4.86 | 4.17 | 1.04× | 1.16× | 15/20 | 18/20 |
| equal-none-medium-exact | 5.68 | 7.11 | 5.29 | 1.08× | 1.25× | 13/20 | 18/20 |
| equal-none-longer-exact | 6.98 | 10.77 | 7.10 | 0.99× | 1.53× | 8/20 | 20/20 |
| equal-snappy-small-exact | 3.75 | 3.95 | 3.75 | 1.02× | 1.06× | 11/20 | 14/20 |
| equal-snappy-medium-exact | 4.51 | 5.69 | 4.65 | 1.00× | 1.28× | 10/20 | 20/20 |
| equal-snappy-longer-exact | 7.28 | 10.27 | 7.30 | 0.99× | 1.38× | 9/20 | 20/20 |
| large-4-exact | 56.80 | 43.81 | 51.35 | 1.13× | 0.86× | 15/20 | 3/20 |
| large-12-exact | 229.40 | 127.11 | 208.09 | 1.10× | 0.60× | 14/20 | 1/20 |
| large-17-exact | 358.75 | 191.96 | 328.54 | 1.09× | 0.57× | 14/20 | 0/20 |
| Q37 URL ranking | 27.95 | 60.26 | 27.48 | 1.01× | 2.22× | 11/20 | 20/20 |

[presence48-a](presence48-a.csv)

