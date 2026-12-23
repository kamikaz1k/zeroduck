### inline-seven versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 101.82 | 50.79 | 92.28 | 1.20× | 0.54× | 9/12 | 0/12 |
| large-8-exact | 279.09 | 90.22 | 169.39 | 1.75× | 0.59× | 11/12 | 0/12 |
| large-12-exact | 518.88 | 139.94 | 212.23 | 2.41× | 0.63× | 12/12 | 2/12 |
| large-17-exact | 1046.53 | 220.61 | 336.74 | 2.72× | 0.68× | 12/12 | 2/12 |
| large-24-exact | 1610.19 | 280.41 | 527.44 | 3.05× | 0.56× | 12/12 | 2/12 |
| large-27-exact | 2325.45 | 404.80 | 677.37 | 3.51× | 0.58× | 12/12 | 1/12 |
| short-le4-exact | 5.97 | 4.76 | 8.75 | 0.62× | 0.49× | 1/12 | 0/12 |
| short-be7-exact | 2.08 | 4.18 | 7.21 | 0.28× | 0.56× | 0/12 | 0/12 |
| short-be8-exact | 3.67 | 4.17 | 3.93 | 0.96× | 1.08× | 4/12 | 10/12 |
| short-utf8-exact | 2.93 | 4.77 | 8.43 | 0.34× | 0.55× | 1/12 | 0/12 |
| short-variable-exact | 4.27 | 4.96 | 7.53 | 0.56× | 0.68× | 0/12 | 1/12 |
| short-single-exact | 1.34 | 3.44 | 1.42 | 0.95× | 2.60× | 5/12 | 12/12 |
| self-hot-exact | 10.77 | 21.02 | 10.37 | 0.95× | 1.98× | 3/12 | 11/12 |
| self-many-exact | 32.86 | 43.91 | 34.94 | 1.01× | 1.29× | 7/12 | 11/12 |
| exact-MobilePhoneModel-8 | 1.49 | 5.73 | 1.50 | 1.01× | 3.86× | 6/12 | 12/12 |
| exact-Title-8 | 132.49 | 180.56 | 129.17 | 1.02× | 1.37× | 7/12 | 11/12 |
| exact-URL-8 | 128.52 | 150.68 | 115.24 | 1.18× | 1.30× | 10/12 | 12/12 |
| exact-Referer-8 | 157.92 | 163.76 | 130.80 | 1.11× | 1.27× | 9/12 | 11/12 |
| phrases8 | 31.08 | 41.12 | 36.10 | 0.94× | 1.23× | 3/12 | 11/12 |
| Q6 distinct phrases | 349.60 | 528.78 | 308.53 | 1.09× | 1.62× | 8/12 | 10/12 |
| Q13 phrase ranking | 386.06 | 545.21 | 316.03 | 1.20× | 1.61× | 7/12 | 11/12 |
| report-Q14-100 | 695.66 | 1362.73 | 728.79 | 0.98× | 2.06× | 6/12 | 12/12 |
| report-Q15-100 | 507.71 | 652.92 | 435.62 | 1.07× | 1.48× | 9/12 | 11/12 |
| Q37 URL ranking | 27.56 | 64.37 | 28.59 | 0.96× | 1.91× | 4/12 | 12/12 |
| Q38 Title ranking | 13.16 | 35.96 | 12.99 | 0.99× | 2.74× | 6/12 | 12/12 |

[inline47-a](inline47-a.csv) · [inline47-b](inline47-b.csv)

