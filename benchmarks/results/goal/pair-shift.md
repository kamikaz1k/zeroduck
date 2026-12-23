### pair-shift versus pair-hot and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-hot | DuckDB | Candidate | vs pair-hot | vs DuckDB | Wins vs pair-hot | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 68.33 | 17.97 | 23.22 | 2.70× | 0.77× | 8/8 | 0/8 |
| composite-sparse | 7.11 | 6.18 | 6.09 | 1.21× | 1.02× | 5/8 | 4/8 |
| composite-hot | 8.69 | 9.69 | 8.98 | 1.02× | 1.10× | 5/8 | 5/8 |
| composite-wide | 40.86 | 19.28 | 35.06 | 1.08× | 0.59× | 7/8 | 0/8 |
| self-many-exact | 46.94 | 37.17 | 38.25 | 1.25× | 1.09× | 7/8 | 6/8 |
| self-many-group | 55.55 | 41.82 | 44.73 | 1.23× | 0.90× | 8/8 | 1/8 |
| exact-URL-8 | 140.22 | 188.47 | 137.47 | 1.03× | 1.12× | 5/8 | 5/8 |
| exact-Referer-8 | 174.19 | 199.03 | 182.61 | 0.85× | 1.08× | 3/8 | 5/8 |
| exact-Title-8 | 132.32 | 173.76 | 135.08 | 0.99× | 1.29× | 4/8 | 7/8 |
| phrases8 | 38.91 | 48.13 | 38.97 | 0.93× | 1.20× | 1/8 | 7/8 |
| top8 | 41.85 | 46.31 | 38.89 | 1.05× | 1.16× | 4/8 | 7/8 |
| Q37 URL ranking | 27.48 | 59.32 | 27.71 | 1.00× | 2.18× | 4/8 | 8/8 |
| Q38 Title ranking | 14.33 | 39.95 | 14.83 | 0.92× | 2.48× | 2/8 | 8/8 |
| report-Q9-8 | 29.35 | 33.13 | 29.81 | 0.98× | 1.09× | 0/8 | 7/8 |
| report-Q11-8 | 13.06 | 14.65 | 13.29 | 0.99× | 1.12× | 4/8 | 6/8 |
| report-Q14-8 | 60.32 | 78.16 | 60.86 | 0.97× | 1.26× | 2/8 | 6/8 |
| report-Q15-8 | 67.09 | 73.57 | 62.96 | 1.04× | 1.04× | 6/8 | 4/8 |
| report-Q9-100 | 336.60 | 1073.54 | 379.38 | 0.96× | 2.55× | 2/8 | 8/8 |
| report-Q11-100 | 95.92 | 147.14 | 101.54 | 0.93× | 1.45× | 2/8 | 8/8 |
| report-Q14-100 | 735.08 | 1289.60 | 824.09 | 0.81× | 1.44× | 3/8 | 5/8 |
| report-Q15-100 | 838.79 | 976.28 | 693.48 | 1.00× | 1.26× | 4/8 | 6/8 |
| Q6 distinct phrases | 351.42 | 465.02 | 432.46 | 0.79× | 1.12× | 1/8 | 5/8 |
| Q13 phrase ranking | 570.38 | 933.54 | 455.12 | 0.82× | 1.44× | 3/8 | 8/8 |

[pair-shifts](pair-shifts.csv)

