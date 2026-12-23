### slot-near versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 307.77 | 500.57 | 301.83 | 1.06× | 1.68× | 12/20 | 19/20 |
| Q13 phrase ranking | 270.29 | 446.81 | 274.87 | 1.01× | 1.68× | 10/20 | 19/20 |
| report-Q14-100 | 530.04 | 1126.43 | 520.56 | 1.01× | 2.11× | 11/20 | 18/20 |
| report-Q15-100 | 447.50 | 663.16 | 427.02 | 1.05× | 1.57× | 14/20 | 20/20 |
| Q37 URL ranking | 28.33 | 64.16 | 29.63 | 0.95× | 2.06× | 7/20 | 18/20 |
| Q38 Title ranking | 13.51 | 36.33 | 13.35 | 1.02× | 2.69× | 10/20 | 19/20 |
| phrases8 | 29.18 | 42.53 | 30.40 | 0.99× | 1.37× | 9/20 | 19/20 |
| top8 | 35.38 | 45.80 | 33.93 | 1.02× | 1.30× | 12/20 | 20/20 |
| report-Q14-8 | 48.92 | 78.11 | 48.94 | 1.00× | 1.55× | 10/20 | 19/20 |
| report-Q15-8 | 54.12 | 62.91 | 53.10 | 1.00× | 1.13× | 14/20 | 19/20 |
| self-spread-group | 12.64 | 20.09 | 12.90 | 0.98× | 1.52× | 8/20 | 19/20 |
| self-many-group | 54.09 | 48.78 | 51.06 | 1.05× | 0.95× | 14/20 | 7/20 |
| self-many-exact | 32.02 | 40.07 | 35.00 | 0.99× | 1.23× | 10/20 | 14/20 |
| many-dense-SNAPPY-group | 91.72 | 58.59 | 100.60 | 0.98× | 0.57× | 9/20 | 3/20 |
| many-sparse-SNAPPY-group | 21.51 | 20.37 | 21.93 | 0.95× | 0.91× | 5/20 | 2/20 |
| exact-Title-8 | 121.84 | 178.69 | 128.85 | 1.00× | 1.45× | 9/20 | 20/20 |
| exact-URL-8 | 119.56 | 183.04 | 137.81 | 1.06× | 1.31× | 11/20 | 16/20 |
| exact-MobilePhoneModel-8 | 1.67 | 6.78 | 1.64 | 1.02× | 4.40× | 10/20 | 20/20 |
| short-le3-group | 3.42 | 5.97 | 3.52 | 0.95× | 1.71× | 9/20 | 20/20 |
| mix-many | 17.26 | 10.73 | 17.91 | 0.99× | 0.61× | 8/20 | 0/20 |
| composite-wide | 27.29 | 21.15 | 26.25 | 1.06× | 0.78× | 11/20 | 2/20 |
| distinct-hot | 9.57 | 19.47 | 9.49 | 0.99× | 1.97× | 10/20 | 20/20 |

[near46-a](near46-a.csv) · [near46-b](near46-b.csv)

