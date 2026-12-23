### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 9.86 | 12.65 | 10.43 | 0.95× | 1.21× | 3/10 | 10/10 |
| report-Q14-8 | 50.79 | 83.92 | 49.54 | 0.99× | 1.61× | 4/10 | 10/10 |
| mix-long | 17.21 | 18.43 | 17.47 | 0.96× | 1.09× | 3/10 | 6/10 |
| mix-many | 17.29 | 11.37 | 17.14 | 1.02× | 0.62× | 7/10 | 0/10 |
| mix-both | 18.06 | 11.08 | 15.33 | 1.00× | 0.63× | 5/10 | 1/10 |
| mix-high | 16.01 | 10.15 | 16.03 | 0.99× | 0.61× | 5/10 | 0/10 |
| mix-low | 15.46 | 11.89 | 15.87 | 0.98× | 0.69× | 4/10 | 1/10 |
| mix-dense | 10.43 | 5.39 | 10.35 | 1.00× | 0.51× | 5/10 | 0/10 |
| composite-hot | 5.97 | 7.45 | 5.79 | 1.06× | 1.29× | 8/10 | 10/10 |
| composite-sparse | 5.48 | 5.74 | 5.25 | 1.06× | 1.13× | 7/10 | 8/10 |
| composite-one | 23.69 | 22.69 | 23.68 | 1.01× | 0.97× | 5/10 | 4/10 |
| composite-wide | 25.17 | 18.83 | 24.90 | 1.02× | 0.74× | 6/10 | 0/10 |
| report-Q15-8 | 52.03 | 64.27 | 49.46 | 1.06× | 1.24× | 8/10 | 9/10 |
| report-Q15-100 | 398.46 | 613.44 | 339.95 | 1.13× | 1.72× | 6/10 | 9/10 |

[comp47-b](comp47-b.csv)

