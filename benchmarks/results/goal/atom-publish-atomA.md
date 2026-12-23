### atom-publish versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 274.79 | 560.91 | 290.51 | 0.92× | 1.78× | 3/10 | 8/10 |
| Q13 phrase ranking | 287.28 | 488.83 | 297.97 | 1.01× | 1.72× | 7/10 | 10/10 |
| report-Q14-100 | 547.34 | 1118.18 | 542.95 | 1.01× | 1.98× | 6/10 | 10/10 |
| report-Q15-100 | 456.77 | 675.95 | 443.63 | 0.97× | 1.54× | 4/10 | 10/10 |
| Q37 URL ranking | 28.27 | 58.75 | 28.86 | 1.00× | 2.05× | 5/10 | 8/10 |
| Q38 Title ranking | 13.27 | 35.54 | 13.35 | 1.01× | 2.59× | 6/10 | 10/10 |
| phrases8 | 29.34 | 40.29 | 30.91 | 0.92× | 1.31× | 2/10 | 10/10 |
| top8 | 39.17 | 61.37 | 41.68 | 0.94× | 1.32× | 3/10 | 7/10 |
| report-Q14-8 | 73.75 | 134.44 | 73.06 | 0.94× | 1.72× | 4/10 | 8/10 |
| report-Q15-8 | 58.62 | 71.76 | 57.54 | 0.97× | 1.11× | 5/10 | 8/10 |
| self-many-exact | 31.50 | 38.11 | 32.13 | 0.97× | 1.17× | 4/10 | 9/10 |
| self-many-group | 57.16 | 56.03 | 59.85 | 0.96× | 0.91× | 4/10 | 3/10 |
| self-spread-group | 13.99 | 21.49 | 13.96 | 0.99× | 1.45× | 4/10 | 10/10 |
| self-dict-group | 4.43 | 6.82 | 4.45 | 0.99× | 1.49× | 5/10 | 10/10 |
| self-hot-group | 14.54 | 22.40 | 14.55 | 0.99× | 1.55× | 4/10 | 10/10 |
| many-sparse-SNAPPY-group | 24.71 | 21.01 | 22.93 | 1.06× | 0.89× | 6/10 | 0/10 |
| many-dense-SNAPPY-group | 88.33 | 49.32 | 85.32 | 1.01× | 0.57× | 5/10 | 0/10 |
| spread-dense-NONE-group | 17.31 | 23.10 | 17.56 | 1.02× | 1.28× | 6/10 | 10/10 |
| exact-Title-8 | 138.96 | 242.66 | 163.79 | 0.95× | 1.44× | 4/10 | 10/10 |
| exact-URL-8 | 138.62 | 160.84 | 119.15 | 1.09× | 1.36× | 5/10 | 9/10 |
| composite-wide | 48.02 | 34.77 | 42.35 | 0.77× | 0.73× | 3/10 | 0/10 |
| composite-sparse | 10.76 | 12.76 | 9.00 | 1.02× | 1.16× | 6/10 | 7/10 |
| composite-hot | 6.82 | 7.79 | 6.89 | 0.99× | 1.16× | 4/10 | 9/10 |
| composite-one | 20.54 | 19.55 | 22.44 | 0.92× | 0.90× | 2/10 | 2/10 |
| mix-high | 17.95 | 11.55 | 15.99 | 1.05× | 0.70× | 7/10 | 0/10 |
| mix-dense | 11.13 | 6.88 | 11.72 | 0.94× | 0.54× | 3/10 | 0/10 |
| mix-many | 18.44 | 12.76 | 22.34 | 0.88× | 0.59× | 4/10 | 0/10 |
| distinct-wide | 9.99 | 18.38 | 13.01 | 0.94× | 1.48× | 5/10 | 10/10 |
| distinct-sparse | 9.51 | 9.58 | 9.78 | 0.78× | 1.01× | 4/10 | 5/10 |

[atom46-a](atom46-a.csv)

