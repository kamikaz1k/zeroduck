### inline-seven versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 101.82 | 56.65 | 102.06 | 1.03× | 0.60× | 3/6 | 0/6 |
| large-8-exact | 446.74 | 123.85 | 246.77 | 1.44× | 0.44× | 5/6 | 0/6 |
| large-12-exact | 486.06 | 146.91 | 214.32 | 2.24× | 0.66× | 6/6 | 1/6 |
| large-17-exact | 1205.92 | 242.09 | 441.60 | 3.15× | 0.64× | 6/6 | 1/6 |
| large-24-exact | 1532.53 | 273.35 | 544.95 | 2.60× | 0.52× | 6/6 | 0/6 |
| large-27-exact | 2093.91 | 441.86 | 702.79 | 3.35× | 0.68× | 6/6 | 1/6 |
| short-le4-exact | 5.60 | 4.48 | 8.38 | 0.62× | 0.51× | 1/6 | 0/6 |
| short-be7-exact | 1.99 | 4.03 | 7.53 | 0.25× | 0.53× | 0/6 | 0/6 |
| short-be8-exact | 4.49 | 4.40 | 3.97 | 0.98× | 1.13× | 3/6 | 5/6 |
| short-utf8-exact | 3.06 | 5.12 | 9.93 | 0.30× | 0.52× | 1/6 | 0/6 |
| short-variable-exact | 4.22 | 4.91 | 7.53 | 0.54× | 0.61× | 0/6 | 0/6 |
| short-single-exact | 1.32 | 3.67 | 1.43 | 0.93× | 2.84× | 1/6 | 6/6 |
| self-hot-exact | 10.34 | 20.05 | 10.37 | 0.91× | 1.84× | 1/6 | 5/6 |
| self-many-exact | 32.57 | 38.70 | 35.23 | 0.93× | 1.14× | 2/6 | 5/6 |
| exact-MobilePhoneModel-8 | 1.49 | 5.68 | 1.50 | 1.01× | 3.84× | 3/6 | 6/6 |
| exact-Title-8 | 136.62 | 196.48 | 150.60 | 0.93× | 1.31× | 3/6 | 5/6 |
| exact-URL-8 | 123.86 | 141.71 | 106.99 | 1.13× | 1.30× | 5/6 | 6/6 |
| exact-Referer-8 | 135.76 | 161.10 | 112.56 | 1.11× | 1.38× | 5/6 | 6/6 |
| phrases8 | 28.88 | 39.44 | 30.95 | 0.97× | 1.26× | 1/6 | 6/6 |
| Q6 distinct phrases | 364.12 | 487.26 | 297.81 | 1.08× | 1.70× | 4/6 | 5/6 |
| Q13 phrase ranking | 291.16 | 429.90 | 299.04 | 1.04× | 1.41× | 3/6 | 5/6 |
| report-Q14-100 | 894.89 | 1732.06 | 849.40 | 1.08× | 2.21× | 3/6 | 6/6 |
| report-Q15-100 | 507.71 | 639.55 | 444.55 | 1.07× | 1.41× | 4/6 | 5/6 |
| Q37 URL ranking | 27.39 | 63.04 | 28.00 | 1.00× | 2.10× | 3/6 | 6/6 |
| Q38 Title ranking | 12.74 | 35.96 | 12.80 | 1.02× | 2.79× | 4/6 | 6/6 |

[inline47-a](inline47-a.csv)

