### pair-bounded versus pair-hot and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-hot | DuckDB | Candidate | vs pair-hot | vs DuckDB | Wins vs pair-hot | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 68.33 | 17.97 | 23.74 | 2.69× | 0.74× | 8/8 | 0/8 |
| composite-sparse | 7.11 | 6.18 | 6.04 | 1.20× | 0.99× | 6/8 | 4/8 |
| composite-hot | 8.69 | 9.69 | 7.51 | 1.10× | 1.18× | 6/8 | 8/8 |
| composite-wide | 40.86 | 19.28 | 31.29 | 1.23× | 0.59× | 5/8 | 0/8 |
| self-many-exact | 46.94 | 37.17 | 33.09 | 1.36× | 1.16× | 8/8 | 7/8 |
| self-many-group | 55.55 | 41.82 | 43.83 | 1.28× | 0.93× | 8/8 | 2/8 |
| exact-URL-8 | 140.22 | 188.47 | 153.57 | 1.05× | 1.19× | 5/8 | 7/8 |
| exact-Referer-8 | 174.19 | 199.03 | 209.86 | 0.92× | 1.09× | 4/8 | 5/8 |
| exact-Title-8 | 132.32 | 173.76 | 149.36 | 0.93× | 1.21× | 2/8 | 7/8 |
| phrases8 | 38.91 | 48.13 | 38.34 | 0.97× | 1.18× | 3/8 | 7/8 |
| top8 | 41.85 | 46.31 | 48.41 | 0.83× | 0.98× | 2/8 | 4/8 |
| Q37 URL ranking | 27.48 | 59.32 | 28.84 | 0.91× | 1.99× | 2/8 | 8/8 |
| Q38 Title ranking | 14.33 | 39.95 | 13.61 | 1.04× | 2.84× | 7/8 | 8/8 |
| report-Q9-8 | 29.35 | 33.13 | 30.60 | 0.96× | 1.10× | 2/8 | 7/8 |
| report-Q11-8 | 13.06 | 14.65 | 12.95 | 0.96× | 1.14× | 3/8 | 6/8 |
| report-Q14-8 | 60.32 | 78.16 | 64.15 | 0.97× | 1.26× | 2/8 | 7/8 |
| report-Q15-8 | 67.09 | 73.57 | 63.18 | 1.04× | 1.03× | 6/8 | 4/8 |
| report-Q9-100 | 336.60 | 1073.54 | 531.24 | 0.59× | 1.46× | 1/8 | 7/8 |
| report-Q11-100 | 95.92 | 147.14 | 106.63 | 0.90× | 1.36× | 1/8 | 7/8 |
| report-Q14-100 | 735.08 | 1289.60 | 772.96 | 0.95× | 1.65× | 3/8 | 7/8 |
| report-Q15-100 | 838.79 | 976.28 | 718.58 | 0.97× | 1.21× | 4/8 | 6/8 |
| Q6 distinct phrases | 351.42 | 465.02 | 440.60 | 0.73× | 1.18× | 2/8 | 5/8 |
| Q13 phrase ranking | 570.38 | 933.54 | 424.67 | 0.98× | 1.70× | 3/8 | 7/8 |

[pair-shifts](pair-shifts.csv)

