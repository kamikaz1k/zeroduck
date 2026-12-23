### composite-fast versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 9.86 | 12.65 | 10.23 | 0.96× | 1.27× | 4/10 | 10/10 |
| report-Q14-8 | 50.79 | 83.92 | 48.76 | 1.01× | 1.67× | 6/10 | 10/10 |
| mix-long | 17.21 | 18.43 | 17.40 | 1.00× | 1.09× | 5/10 | 7/10 |
| mix-many | 17.29 | 11.37 | 17.92 | 0.97× | 0.63× | 5/10 | 0/10 |
| mix-both | 18.06 | 11.08 | 20.19 | 0.99× | 0.62× | 5/10 | 1/10 |
| mix-high | 16.01 | 10.15 | 16.76 | 0.90× | 0.58× | 3/10 | 0/10 |
| mix-low | 15.46 | 11.89 | 15.84 | 1.01× | 0.72× | 6/10 | 2/10 |
| mix-dense | 10.43 | 5.39 | 10.64 | 0.98× | 0.50× | 3/10 | 0/10 |
| composite-hot | 5.97 | 7.45 | 5.96 | 0.99× | 1.27× | 4/10 | 10/10 |
| composite-sparse | 5.48 | 5.74 | 5.12 | 1.09× | 1.19× | 8/10 | 10/10 |
| composite-one | 23.69 | 22.69 | 26.10 | 0.97× | 0.91× | 4/10 | 4/10 |
| composite-wide | 25.17 | 18.83 | 24.77 | 0.98× | 0.73× | 4/10 | 0/10 |
| report-Q15-8 | 52.03 | 64.27 | 57.44 | 1.00× | 1.14× | 5/10 | 7/10 |
| report-Q15-100 | 398.46 | 613.44 | 387.56 | 1.01× | 1.52× | 5/10 | 9/10 |

[comp47-b](comp47-b.csv)

