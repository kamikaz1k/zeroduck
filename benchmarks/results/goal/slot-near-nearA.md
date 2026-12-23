### slot-near versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 282.70 | 492.13 | 285.72 | 0.99× | 1.75× | 5/10 | 10/10 |
| Q13 phrase ranking | 264.95 | 424.43 | 268.17 | 1.04× | 1.69× | 6/10 | 10/10 |
| report-Q14-100 | 537.36 | 1148.80 | 605.00 | 1.03× | 1.87× | 6/10 | 9/10 |
| report-Q15-100 | 457.54 | 701.68 | 465.74 | 1.08× | 1.44× | 8/10 | 10/10 |
| Q37 URL ranking | 28.40 | 65.45 | 30.45 | 0.95× | 1.98× | 3/10 | 9/10 |
| Q38 Title ranking | 22.78 | 66.64 | 22.14 | 1.02× | 2.84× | 5/10 | 9/10 |
| phrases8 | 30.64 | 49.10 | 30.70 | 0.96× | 1.42× | 4/10 | 9/10 |
| top8 | 38.66 | 48.90 | 34.72 | 1.06× | 1.36× | 8/10 | 10/10 |
| report-Q14-8 | 49.41 | 78.11 | 49.16 | 1.01× | 1.53× | 6/10 | 9/10 |
| report-Q15-8 | 54.12 | 58.68 | 52.68 | 1.01× | 1.11× | 9/10 | 10/10 |
| self-spread-group | 12.68 | 20.32 | 13.51 | 0.99× | 1.51× | 4/10 | 10/10 |
| self-many-group | 58.28 | 46.94 | 50.95 | 1.10× | 0.95× | 7/10 | 3/10 |
| self-many-exact | 31.92 | 39.62 | 31.28 | 0.99× | 1.24× | 5/10 | 9/10 |
| many-dense-SNAPPY-group | 80.41 | 46.28 | 81.24 | 0.97× | 0.57× | 4/10 | 0/10 |
| many-sparse-SNAPPY-group | 25.49 | 21.93 | 26.90 | 0.95× | 0.84× | 2/10 | 0/10 |
| exact-Title-8 | 119.10 | 178.69 | 131.75 | 0.92× | 1.43× | 3/10 | 10/10 |
| exact-URL-8 | 116.11 | 150.33 | 118.46 | 0.99× | 1.26× | 5/10 | 7/10 |
| exact-MobilePhoneModel-8 | 1.70 | 6.78 | 1.58 | 1.02× | 4.56× | 5/10 | 10/10 |
| short-le3-group | 3.36 | 5.97 | 3.61 | 1.00× | 1.82× | 5/10 | 10/10 |
| mix-many | 17.69 | 10.73 | 18.20 | 0.97× | 0.59× | 3/10 | 0/10 |
| composite-wide | 29.06 | 23.40 | 27.50 | 1.09× | 0.81× | 6/10 | 1/10 |
| distinct-hot | 9.13 | 17.66 | 8.98 | 1.02× | 1.99× | 6/10 | 10/10 |

[near46-a](near46-a.csv)

