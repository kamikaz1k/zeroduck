### pair-fold versus pair-hot and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-hot | DuckDB | Candidate | vs pair-hot | vs DuckDB | Wins vs pair-hot | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 95.25 | 43.14 | 58.70 | 2.28× | 0.64× | 5/6 | 1/6 |
| composite-wide | 57.53 | 23.16 | 46.46 | 1.07× | 0.49× | 4/6 | 0/6 |
| composite-hot | 9.45 | 10.25 | 8.04 | 1.18× | 1.28× | 4/6 | 6/6 |
| composite-sparse | 9.04 | 7.22 | 8.03 | 1.25× | 0.79× | 4/6 | 1/6 |
| report-Q15-8 | 73.24 | 77.69 | 82.61 | 1.01× | 0.92× | 3/6 | 2/6 |
| report-Q14-8 | 81.86 | 89.13 | 65.28 | 1.21× | 1.34× | 5/6 | 6/6 |
| Q37 URL ranking | 30.29 | 63.12 | 31.58 | 0.97× | 2.13× | 2/6 | 6/6 |
| Q38 Title ranking | 16.81 | 41.45 | 15.27 | 1.03× | 2.73× | 3/6 | 6/6 |
| self-many-exact | 80.84 | 51.31 | 54.92 | 1.39× | 1.06× | 6/6 | 4/6 |
| self-many-group | 163.99 | 75.65 | 153.76 | 1.06× | 0.63× | 3/6 | 0/6 |
| self-spread-group | 16.07 | 28.22 | 16.64 | 0.97× | 1.62× | 3/6 | 5/6 |
| exact-URL-8 | 257.51 | 222.45 | 178.57 | 1.29× | 1.17× | 5/6 | 4/6 |
| exact-Title-8 | 225.04 | 326.03 | 305.59 | 0.77× | 1.04× | 3/6 | 3/6 |
| exact-Referer-8 | 278.10 | 224.69 | 233.95 | 0.88× | 0.98× | 2/6 | 3/6 |
| phrases8 | 44.94 | 80.19 | 69.34 | 0.66× | 1.02× | 1/6 | 3/6 |
| top8 | 49.03 | 53.93 | 44.64 | 1.14× | 1.08× | 4/6 | 6/6 |
| Q6 distinct phrases | 450.67 | 595.18 | 426.95 | 1.21× | 1.22× | 3/6 | 5/6 |
| Q13 phrase ranking | 474.63 | 574.38 | 498.33 | 0.89× | 1.28× | 2/6 | 4/6 |
| report-Q14-100 | 793.19 | 1366.97 | 704.26 | 1.06× | 1.94× | 3/6 | 5/6 |
| report-Q15-100 | 812.22 | 890.58 | 782.57 | 1.09× | 1.14× | 4/6 | 5/6 |

[pair-slot-fold](pair-slot-fold.csv)

