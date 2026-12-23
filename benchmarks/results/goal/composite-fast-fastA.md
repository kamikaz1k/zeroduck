### composite-fast versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 396.27 | 612.44 | 429.18 | 1.02× | 1.54× | 5/10 | 10/10 |
| report-Q15-8 | 53.20 | 60.88 | 58.02 | 0.98× | 1.09× | 5/10 | 7/10 |
| composite-wide | 25.05 | 17.72 | 24.83 | 1.02× | 0.70× | 6/10 | 1/10 |
| composite-one | 18.92 | 17.78 | 18.71 | 1.01× | 0.93× | 5/10 | 2/10 |
| composite-sparse | 5.44 | 6.30 | 5.36 | 1.02× | 1.19× | 6/10 | 9/10 |
| composite-hot | 6.13 | 7.54 | 5.93 | 1.00× | 1.27× | 5/10 | 10/10 |
| mix-dense | 10.66 | 5.63 | 10.66 | 0.98× | 0.48× | 4/10 | 0/10 |
| mix-low | 15.03 | 11.25 | 15.48 | 0.97× | 0.71× | 2/10 | 0/10 |
| mix-high | 16.24 | 12.67 | 16.72 | 0.96× | 0.73× | 3/10 | 0/10 |
| mix-both | 16.82 | 10.36 | 16.15 | 0.96× | 0.66× | 3/10 | 0/10 |
| mix-many | 20.07 | 13.89 | 19.57 | 0.95× | 0.66× | 3/10 | 0/10 |
| mix-long | 17.05 | 17.10 | 17.03 | 0.98× | 0.90× | 5/10 | 4/10 |
| report-Q14-8 | 48.47 | 76.18 | 50.35 | 0.98× | 1.51× | 3/10 | 9/10 |
| report-Q11-8 | 9.24 | 12.72 | 9.45 | 0.96× | 1.35× | 2/10 | 10/10 |

[comp47-a](comp47-a.csv)

