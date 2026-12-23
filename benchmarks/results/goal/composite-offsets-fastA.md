### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 396.27 | 612.44 | 351.75 | 1.14× | 1.78× | 9/10 | 10/10 |
| report-Q15-8 | 53.20 | 60.88 | 51.51 | 1.05× | 1.20× | 6/10 | 9/10 |
| composite-wide | 25.05 | 17.72 | 25.13 | 1.02× | 0.73× | 7/10 | 1/10 |
| composite-one | 18.92 | 17.78 | 18.26 | 1.03× | 0.97× | 6/10 | 3/10 |
| composite-sparse | 5.44 | 6.30 | 5.78 | 0.94× | 1.10× | 3/10 | 7/10 |
| composite-hot | 6.13 | 7.54 | 5.87 | 1.07× | 1.30× | 7/10 | 10/10 |
| mix-dense | 10.66 | 5.63 | 10.39 | 1.01× | 0.52× | 6/10 | 0/10 |
| mix-low | 15.03 | 11.25 | 15.44 | 0.97× | 0.73× | 2/10 | 0/10 |
| mix-high | 16.24 | 12.67 | 16.48 | 1.01× | 0.75× | 6/10 | 1/10 |
| mix-both | 16.82 | 10.36 | 17.84 | 0.92× | 0.64× | 3/10 | 0/10 |
| mix-many | 20.07 | 13.89 | 17.77 | 1.10× | 0.71× | 9/10 | 1/10 |
| mix-long | 17.05 | 17.10 | 16.43 | 1.01× | 1.04× | 5/10 | 6/10 |
| report-Q14-8 | 48.47 | 76.18 | 52.53 | 0.92× | 1.40× | 1/10 | 9/10 |
| report-Q11-8 | 9.24 | 12.72 | 9.72 | 0.93× | 1.35× | 2/10 | 10/10 |

[comp47-a](comp47-a.csv)

