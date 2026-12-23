### composite-look versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 398.46 | 612.44 | 378.85 | 1.11× | 1.53× | 13/20 | 19/20 |
| report-Q15-8 | 52.35 | 61.66 | 50.21 | 1.06× | 1.21× | 14/20 | 17/20 |
| composite-wide | 25.05 | 17.80 | 25.36 | 0.97× | 0.71× | 8/20 | 0/20 |
| composite-one | 20.20 | 18.86 | 21.15 | 1.07× | 1.00× | 12/20 | 10/20 |
| composite-sparse | 5.44 | 6.10 | 5.47 | 0.98× | 1.14× | 8/20 | 17/20 |
| composite-hot | 6.04 | 7.48 | 5.96 | 1.03× | 1.27× | 12/20 | 19/20 |
| mix-dense | 10.46 | 5.46 | 10.54 | 1.00× | 0.52× | 11/20 | 0/20 |
| mix-low | 15.27 | 11.26 | 15.53 | 0.98× | 0.72× | 7/20 | 1/20 |
| mix-high | 16.24 | 11.26 | 15.64 | 1.01× | 0.68× | 12/20 | 0/20 |
| mix-both | 16.82 | 10.47 | 15.79 | 0.99× | 0.65× | 9/20 | 2/20 |
| mix-many | 18.32 | 12.78 | 17.28 | 1.05× | 0.68× | 13/20 | 1/20 |
| mix-long | 17.11 | 17.70 | 16.36 | 1.01× | 1.06× | 11/20 | 11/20 |
| report-Q14-8 | 48.54 | 78.63 | 48.82 | 0.99× | 1.61× | 10/20 | 20/20 |
| report-Q11-8 | 9.50 | 12.72 | 9.38 | 1.00× | 1.35× | 9/20 | 20/20 |

[comp47-a](comp47-a.csv) · [comp47-b](comp47-b.csv)

