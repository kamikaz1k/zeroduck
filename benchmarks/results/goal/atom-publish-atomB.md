### atom-publish versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.95 | 8.93 | 8.83 | 1.00× | 1.15× | 5/10 | 6/10 |
| distinct-wide | 15.13 | 23.46 | 14.48 | 1.09× | 1.79× | 5/10 | 10/10 |
| mix-many | 20.45 | 12.29 | 19.82 | 1.01× | 0.59× | 6/10 | 0/10 |
| mix-dense | 12.56 | 6.82 | 13.09 | 0.99× | 0.53× | 5/10 | 0/10 |
| mix-high | 25.51 | 18.24 | 26.41 | 1.03× | 0.64× | 6/10 | 1/10 |
| composite-one | 20.44 | 18.75 | 21.12 | 1.01× | 0.92× | 6/10 | 3/10 |
| composite-hot | 7.00 | 8.01 | 6.72 | 1.02× | 1.22× | 8/10 | 10/10 |
| composite-sparse | 5.65 | 6.27 | 5.67 | 0.99× | 1.09× | 5/10 | 8/10 |
| composite-wide | 27.96 | 21.21 | 27.44 | 0.97× | 0.73× | 4/10 | 1/10 |
| exact-URL-8 | 112.49 | 152.21 | 113.04 | 0.99× | 1.39× | 5/10 | 10/10 |
| exact-Title-8 | 130.40 | 201.54 | 143.28 | 0.91× | 1.37× | 2/10 | 9/10 |
| spread-dense-NONE-group | 17.20 | 22.26 | 16.93 | 1.00× | 1.34× | 5/10 | 10/10 |
| many-dense-SNAPPY-group | 95.55 | 49.96 | 107.31 | 0.98× | 0.55× | 4/10 | 1/10 |
| many-sparse-SNAPPY-group | 22.24 | 18.70 | 21.96 | 0.98× | 0.84× | 4/10 | 2/10 |
| self-hot-group | 14.64 | 22.57 | 14.68 | 1.01× | 1.52× | 6/10 | 9/10 |
| self-dict-group | 4.38 | 6.43 | 4.23 | 1.03× | 1.51× | 7/10 | 10/10 |
| self-spread-group | 15.76 | 23.66 | 15.59 | 0.98× | 1.53× | 4/10 | 10/10 |
| self-many-group | 53.80 | 48.03 | 53.90 | 1.00× | 0.88× | 4/10 | 1/10 |
| self-many-exact | 32.54 | 37.80 | 32.26 | 1.02× | 1.19× | 5/10 | 8/10 |
| report-Q15-8 | 52.40 | 63.00 | 58.77 | 0.95× | 1.12× | 1/10 | 9/10 |
| report-Q14-8 | 49.12 | 80.74 | 48.55 | 1.02× | 1.69× | 6/10 | 10/10 |
| top8 | 32.92 | 47.21 | 33.47 | 0.97× | 1.35× | 1/10 | 10/10 |
| phrases8 | 32.74 | 59.43 | 35.87 | 0.93× | 1.52× | 3/10 | 8/10 |
| Q38 Title ranking | 13.71 | 36.74 | 13.24 | 1.03× | 2.77× | 7/10 | 10/10 |
| Q37 URL ranking | 27.98 | 63.76 | 28.41 | 0.98× | 2.19× | 1/10 | 10/10 |
| report-Q15-100 | 447.05 | 742.38 | 435.06 | 1.01× | 1.64× | 6/10 | 7/10 |
| report-Q14-100 | 467.93 | 1349.60 | 516.86 | 0.92× | 2.44× | 3/10 | 10/10 |
| Q13 phrase ranking | 320.31 | 553.55 | 331.23 | 1.06× | 1.73× | 7/10 | 10/10 |
| Q6 distinct phrases | 303.44 | 463.64 | 294.31 | 1.00× | 1.47× | 5/10 | 9/10 |

[atom46-b](atom46-b.csv)

