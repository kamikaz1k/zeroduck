### slot-near versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-hot | 11.17 | 21.23 | 11.44 | 0.98× | 1.87× | 4/10 | 10/10 |
| composite-wide | 26.45 | 20.63 | 26.25 | 1.02× | 0.76× | 5/10 | 1/10 |
| mix-many | 16.96 | 11.40 | 17.15 | 0.99× | 0.62× | 5/10 | 0/10 |
| short-le3-group | 3.45 | 5.98 | 3.51 | 0.93× | 1.51× | 4/10 | 10/10 |
| exact-MobilePhoneModel-8 | 1.67 | 6.82 | 1.72 | 1.08× | 4.39× | 5/10 | 10/10 |
| exact-URL-8 | 169.22 | 199.11 | 139.52 | 1.16× | 1.39× | 6/10 | 9/10 |
| exact-Title-8 | 126.39 | 172.33 | 125.96 | 1.05× | 1.45× | 6/10 | 10/10 |
| many-sparse-SNAPPY-group | 20.88 | 20.18 | 20.81 | 0.97× | 0.95× | 3/10 | 2/10 |
| many-dense-SNAPPY-group | 149.09 | 81.18 | 139.55 | 1.03× | 0.57× | 5/10 | 3/10 |
| self-many-exact | 35.89 | 44.34 | 38.57 | 0.96× | 1.09× | 5/10 | 5/10 |
| self-many-group | 52.36 | 49.90 | 51.17 | 1.04× | 0.94× | 7/10 | 4/10 |
| self-spread-group | 12.60 | 20.07 | 12.13 | 0.98× | 1.54× | 4/10 | 9/10 |
| report-Q15-8 | 53.94 | 63.39 | 53.99 | 1.00× | 1.18× | 5/10 | 9/10 |
| report-Q14-8 | 48.05 | 80.77 | 48.82 | 0.99× | 1.57× | 4/10 | 10/10 |
| top8 | 33.28 | 42.62 | 32.83 | 0.99× | 1.29× | 4/10 | 10/10 |
| phrases8 | 28.98 | 40.10 | 28.76 | 1.00× | 1.34× | 5/10 | 10/10 |
| Q38 Title ranking | 13.06 | 34.56 | 13.17 | 1.02× | 2.64× | 5/10 | 10/10 |
| Q37 URL ranking | 27.60 | 62.92 | 29.14 | 0.96× | 2.18× | 4/10 | 9/10 |
| report-Q15-100 | 447.50 | 652.92 | 413.57 | 1.04× | 1.58× | 6/10 | 10/10 |
| report-Q14-100 | 530.04 | 1069.20 | 435.28 | 0.99× | 2.20× | 5/10 | 9/10 |
| Q13 phrase ranking | 282.80 | 490.84 | 293.41 | 0.95× | 1.59× | 4/10 | 9/10 |
| Q6 distinct phrases | 375.78 | 618.25 | 354.17 | 1.06× | 1.68× | 7/10 | 9/10 |

[near46-b](near46-b.csv)

