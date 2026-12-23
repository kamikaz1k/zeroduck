### composite-look versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 9.86 | 12.65 | 9.38 | 1.00× | 1.35× | 4/10 | 10/10 |
| report-Q14-8 | 50.79 | 83.92 | 49.41 | 1.00× | 1.62× | 5/10 | 10/10 |
| mix-long | 17.21 | 18.43 | 16.72 | 1.01× | 1.09× | 5/10 | 6/10 |
| mix-many | 17.29 | 11.37 | 16.73 | 1.04× | 0.63× | 7/10 | 0/10 |
| mix-both | 18.06 | 11.08 | 15.60 | 1.00× | 0.62× | 5/10 | 1/10 |
| mix-high | 16.01 | 10.15 | 15.56 | 1.04× | 0.64× | 8/10 | 0/10 |
| mix-low | 15.46 | 11.89 | 17.62 | 1.00× | 0.65× | 5/10 | 1/10 |
| mix-dense | 10.43 | 5.39 | 10.46 | 0.99× | 0.51× | 5/10 | 0/10 |
| composite-hot | 5.97 | 7.45 | 5.99 | 1.00× | 1.25× | 5/10 | 9/10 |
| composite-sparse | 5.48 | 5.74 | 5.38 | 0.98× | 1.10× | 4/10 | 8/10 |
| composite-one | 23.69 | 22.69 | 23.67 | 1.04× | 1.02× | 5/10 | 5/10 |
| composite-wide | 25.17 | 18.83 | 24.93 | 0.97× | 0.73× | 4/10 | 0/10 |
| report-Q15-8 | 52.03 | 64.27 | 50.77 | 1.07× | 1.21× | 7/10 | 8/10 |
| report-Q15-100 | 398.46 | 613.44 | 396.54 | 0.99× | 1.50× | 5/10 | 9/10 |

[comp47-b](comp47-b.csv)

