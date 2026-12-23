### composite-look versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 396.27 | 612.44 | 353.77 | 1.15× | 1.71× | 8/10 | 10/10 |
| report-Q15-8 | 53.20 | 60.88 | 49.44 | 1.06× | 1.21× | 7/10 | 9/10 |
| composite-wide | 25.05 | 17.72 | 27.32 | 0.96× | 0.69× | 4/10 | 0/10 |
| composite-one | 18.92 | 17.78 | 17.84 | 1.07× | 0.99× | 7/10 | 5/10 |
| composite-sparse | 5.44 | 6.30 | 5.47 | 0.98× | 1.19× | 4/10 | 9/10 |
| composite-hot | 6.13 | 7.54 | 5.90 | 1.04× | 1.31× | 7/10 | 10/10 |
| mix-dense | 10.66 | 5.63 | 10.63 | 1.01× | 0.53× | 6/10 | 0/10 |
| mix-low | 15.03 | 11.25 | 15.20 | 0.97× | 0.74× | 2/10 | 0/10 |
| mix-high | 16.24 | 12.67 | 16.34 | 0.98× | 0.74× | 4/10 | 0/10 |
| mix-both | 16.82 | 10.36 | 16.42 | 0.99× | 0.67× | 4/10 | 1/10 |
| mix-many | 20.07 | 13.89 | 19.60 | 1.06× | 0.72× | 6/10 | 1/10 |
| mix-long | 17.05 | 17.10 | 16.36 | 1.03× | 0.99× | 6/10 | 5/10 |
| report-Q14-8 | 48.47 | 76.18 | 48.05 | 0.99× | 1.54× | 5/10 | 10/10 |
| report-Q11-8 | 9.24 | 12.72 | 9.31 | 1.00× | 1.35× | 5/10 | 10/10 |

[comp47-a](comp47-a.csv)

