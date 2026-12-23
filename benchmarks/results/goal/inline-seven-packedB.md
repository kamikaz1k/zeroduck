### inline-seven versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q38 Title ranking | 14.37 | 36.04 | 15.03 | 0.94× | 2.63× | 2/6 | 6/6 |
| Q37 URL ranking | 31.27 | 64.37 | 37.27 | 0.91× | 1.76× | 1/6 | 6/6 |
| report-Q15-100 | 517.09 | 678.71 | 430.62 | 1.19× | 1.64× | 5/6 | 6/6 |
| report-Q14-100 | 546.12 | 1050.74 | 665.19 | 0.94× | 1.70× | 3/6 | 6/6 |
| Q13 phrase ranking | 480.58 | 594.94 | 327.63 | 1.50× | 1.82× | 4/6 | 6/6 |
| Q6 distinct phrases | 338.51 | 564.76 | 308.53 | 1.09× | 1.50× | 4/6 | 5/6 |
| phrases8 | 49.16 | 84.26 | 51.90 | 0.86× | 1.16× | 2/6 | 5/6 |
| exact-Referer-8 | 206.09 | 178.54 | 149.40 | 1.29× | 1.18× | 4/6 | 5/6 |
| exact-URL-8 | 259.57 | 198.03 | 137.80 | 1.84× | 1.33× | 5/6 | 6/6 |
| exact-Title-8 | 127.85 | 169.76 | 119.94 | 1.02× | 1.38× | 4/6 | 6/6 |
| exact-MobilePhoneModel-8 | 1.49 | 5.81 | 1.49 | 1.01× | 3.86× | 3/6 | 6/6 |
| self-many-exact | 38.16 | 50.42 | 34.77 | 1.10× | 1.41× | 5/6 | 6/6 |
| self-hot-exact | 10.77 | 23.24 | 10.32 | 0.98× | 2.13× | 2/6 | 6/6 |
| short-single-exact | 1.38 | 3.39 | 1.40 | 1.02× | 2.49× | 4/6 | 6/6 |
| short-variable-exact | 4.41 | 5.27 | 7.40 | 0.65× | 0.69× | 0/6 | 1/6 |
| short-utf8-exact | 2.78 | 4.65 | 8.01 | 0.36× | 0.55× | 0/6 | 0/6 |
| short-be8-exact | 3.47 | 4.01 | 3.60 | 0.95× | 1.06× | 1/6 | 5/6 |
| short-be7-exact | 2.20 | 4.41 | 7.21 | 0.30× | 0.63× | 0/6 | 0/6 |
| short-le4-exact | 6.18 | 5.32 | 9.93 | 0.66× | 0.48× | 0/6 | 0/6 |
| large-27-exact | 2465.86 | 363.74 | 672.96 | 3.80× | 0.57× | 6/6 | 0/6 |
| large-24-exact | 1632.05 | 289.15 | 517.86 | 3.38× | 0.57× | 6/6 | 2/6 |
| large-17-exact | 824.67 | 213.79 | 297.13 | 2.72× | 0.68× | 6/6 | 1/6 |
| large-12-exact | 668.80 | 133.98 | 205.79 | 2.75× | 0.62× | 6/6 | 1/6 |
| large-8-exact | 229.31 | 78.82 | 130.16 | 1.80× | 0.61× | 6/6 | 0/6 |
| large-4-exact | 127.83 | 43.92 | 82.91 | 1.61× | 0.50× | 6/6 | 0/6 |

[inline47-b](inline47-b.csv)

