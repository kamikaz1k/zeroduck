### publish-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 284.06 | 431.27 | 269.90 | 1.04× | 1.66× | 21/40 | 36/40 |
| Q13 phrase ranking | 302.11 | 490.85 | 283.44 | 1.00× | 1.63× | 20/40 | 39/40 |
| report-Q15-100 | 403.87 | 628.52 | 393.26 | 0.99× | 1.63× | 18/40 | 37/40 |
| Q5 distinct users | 106.51 | 319.31 | 106.61 | 1.01× | 2.95× | 22/40 | 40/40 |
| phrases8 | 29.04 | 37.33 | 27.66 | 1.04× | 1.33× | 31/40 | 38/40 |
| top8 | 33.45 | 42.51 | 33.28 | 1.00× | 1.25× | 20/40 | 40/40 |
| exact-Title-8 | 123.27 | 170.38 | 119.27 | 1.02× | 1.44× | 24/40 | 37/40 |
| exact-URL-8 | 117.10 | 154.21 | 108.82 | 1.03× | 1.41× | 27/40 | 35/40 |
| exact-Referer-8 | 116.24 | 156.49 | 117.47 | 1.03× | 1.33× | 26/40 | 34/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.75 | 1.41 | 0.98× | 4.14× | 17/40 | 40/40 |
| self-hot-exact | 8.73 | 18.41 | 8.69 | 1.00× | 2.06× | 20/40 | 40/40 |
| self-many-exact | 32.06 | 42.22 | 28.81 | 1.16× | 1.50× | 33/40 | 38/40 |
| self-dict-exact | 2.19 | 4.88 | 2.20 | 0.98× | 2.18× | 18/40 | 40/40 |
| self-spread-exact | 8.77 | 19.38 | 8.80 | 1.00× | 2.06× | 20/40 | 40/40 |
| short-variable-exact | 4.14 | 4.82 | 4.15 | 1.00× | 1.16× | 20/40 | 34/40 |
| short-be2-exact | 1.53 | 3.55 | 1.47 | 1.01× | 2.41× | 24/40 | 40/40 |
| short-le3-exact | 1.70 | 3.82 | 1.72 | 1.02× | 2.27× | 24/40 | 40/40 |
| short-be16-exact | 5.44 | 4.83 | 5.25 | 1.02× | 0.83× | 22/40 | 6/40 |
| short-digits-exact | 3.07 | 4.35 | 3.21 | 0.98× | 1.44× | 16/40 | 35/40 |
| short-collisions-exact | 3.30 | 3.37 | 2.76 | 1.02× | 1.09× | 25/40 | 29/40 |
| equal-none-small-exact | 3.78 | 4.23 | 3.80 | 1.03× | 1.06× | 24/40 | 31/40 |
| equal-none-border-exact | 4.25 | 4.74 | 4.20 | 1.03× | 1.13× | 23/40 | 34/40 |
| equal-none-medium-exact | 5.00 | 6.24 | 4.72 | 1.01× | 1.23× | 21/40 | 38/40 |
| equal-none-longer-exact | 7.07 | 10.49 | 7.10 | 1.00× | 1.47× | 18/40 | 40/40 |
| equal-snappy-small-exact | 3.82 | 4.05 | 3.78 | 1.01× | 1.04× | 22/40 | 25/40 |
| equal-snappy-medium-exact | 4.50 | 5.63 | 4.66 | 0.97× | 1.21× | 16/40 | 37/40 |
| equal-snappy-longer-exact | 7.34 | 10.43 | 7.48 | 1.00× | 1.41× | 20/40 | 40/40 |
| large-4-exact | 53.22 | 40.43 | 47.86 | 1.15× | 0.89× | 34/40 | 4/40 |
| large-12-exact | 227.56 | 120.78 | 201.86 | 1.15× | 0.59× | 31/40 | 1/40 |
| large-17-exact | 366.59 | 191.09 | 327.17 | 1.11× | 0.57× | 28/40 | 1/40 |
| Q37 URL ranking | 27.42 | 60.06 | 27.56 | 0.99× | 2.14× | 18/40 | 40/40 |

[presence48-a](presence48-a.csv) · [presence48-b](presence48-b.csv)

