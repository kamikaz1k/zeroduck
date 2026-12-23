### page-compared versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 259.43 | 396.72 | 257.51 | 0.97× | 1.55× | 11/24 | 23/24 |
| Q13 phrase ranking | 274.98 | 440.67 | 262.67 | 1.02× | 1.58× | 14/24 | 22/24 |
| report-Q14-100 | 399.23 | 957.57 | 407.89 | 1.01× | 2.22× | 12/24 | 24/24 |
| report-Q15-100 | 386.95 | 626.91 | 363.95 | 1.06× | 1.69× | 15/24 | 23/24 |
| exact-Title-8 | 131.99 | 190.39 | 137.52 | 1.01× | 1.39× | 13/24 | 21/24 |
| exact-URL-8 | 112.66 | 159.17 | 117.55 | 0.98× | 1.37× | 11/24 | 21/24 |
| exact-Referer-8 | 111.22 | 157.70 | 123.85 | 0.98× | 1.30× | 9/24 | 20/24 |
| mix-long | 17.39 | 17.59 | 16.89 | 1.01× | 0.97× | 13/24 | 11/24 |
| exact-MobilePhoneModel-8 | 1.33 | 5.54 | 1.37 | 0.96× | 3.93× | 10/24 | 24/24 |
| many-dense-SNAPPY-group | 85.57 | 50.08 | 84.67 | 1.03× | 0.60× | 14/24 | 1/24 |
| self-hot-group | 13.87 | 20.02 | 13.54 | 0.99× | 1.47× | 10/24 | 24/24 |
| self-dict-group | 4.38 | 6.82 | 4.48 | 1.04× | 1.63× | 14/24 | 24/24 |
| self-spread-group | 13.10 | 20.28 | 13.42 | 0.99× | 1.53× | 11/24 | 24/24 |
| short-variable-exact | 4.14 | 4.72 | 3.97 | 1.02× | 1.13× | 16/24 | 19/24 |
| short-be2-group | 2.92 | 5.07 | 2.75 | 1.01× | 1.65× | 13/24 | 24/24 |
| short-be16-group | 6.06 | 4.78 | 5.97 | 1.02× | 0.80× | 15/24 | 3/24 |
| short-collisions-exact | 3.07 | 3.27 | 3.91 | 0.90× | 0.92× | 2/24 | 8/24 |
| Q37 URL ranking | 28.40 | 61.29 | 28.45 | 1.00× | 2.01× | 12/24 | 24/24 |
| Q38 Title ranking | 13.27 | 34.18 | 13.02 | 0.99× | 2.62× | 11/24 | 24/24 |
| equal-none-small-exact | 3.74 | 4.06 | 3.69 | 0.95× | 1.08× | 10/24 | 15/24 |
| equal-none-border-exact | 4.21 | 4.69 | 4.16 | 1.04× | 1.21× | 14/24 | 20/24 |
| equal-none-medium-exact | 5.19 | 6.58 | 4.86 | 1.06× | 1.28× | 14/24 | 19/24 |
| equal-none-longer-exact | 7.82 | 11.24 | 7.41 | 1.03× | 1.53× | 14/24 | 21/24 |
| equal-snappy-longer-group | 9.27 | 11.58 | 9.30 | 1.01× | 1.20× | 15/24 | 23/24 |
| equal-snappy-medium-group | 6.98 | 6.23 | 6.81 | 1.01× | 0.89× | 13/24 | 4/24 |
| equal-snappy-border-group | 6.46 | 4.98 | 6.40 | 0.99× | 0.77× | 12/24 | 2/24 |
| equal-snappy-small-group | 5.02 | 4.48 | 5.13 | 0.97× | 0.84× | 7/24 | 1/24 |

[strings47-a](strings47-a.csv) · [strings47-b](strings47-b.csv)

