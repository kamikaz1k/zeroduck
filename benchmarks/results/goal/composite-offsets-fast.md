### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 398.46 | 612.44 | 345.42 | 1.14× | 1.74× | 15/20 | 19/20 |
| report-Q15-8 | 52.35 | 61.66 | 49.96 | 1.05× | 1.21× | 14/20 | 18/20 |
| composite-wide | 25.05 | 17.80 | 24.94 | 1.02× | 0.74× | 13/20 | 1/20 |
| composite-one | 20.20 | 18.86 | 19.45 | 1.03× | 0.97× | 11/20 | 7/20 |
| composite-sparse | 5.44 | 6.10 | 5.54 | 0.99× | 1.12× | 10/20 | 15/20 |
| composite-hot | 6.04 | 7.48 | 5.84 | 1.07× | 1.29× | 15/20 | 20/20 |
| mix-dense | 10.46 | 5.46 | 10.39 | 1.01× | 0.51× | 11/20 | 0/20 |
| mix-low | 15.27 | 11.26 | 15.61 | 0.98× | 0.71× | 6/20 | 1/20 |
| mix-high | 16.24 | 11.26 | 16.33 | 1.01× | 0.68× | 11/20 | 1/20 |
| mix-both | 16.82 | 10.47 | 16.96 | 0.98× | 0.63× | 8/20 | 1/20 |
| mix-many | 18.32 | 12.78 | 17.14 | 1.05× | 0.68× | 16/20 | 1/20 |
| mix-long | 17.11 | 17.70 | 16.97 | 0.97× | 1.06× | 8/20 | 12/20 |
| report-Q14-8 | 48.54 | 78.63 | 49.96 | 0.97× | 1.53× | 5/20 | 19/20 |
| report-Q11-8 | 9.50 | 12.72 | 10.08 | 0.94× | 1.26× | 5/20 | 20/20 |

[comp47-a](comp47-a.csv) · [comp47-b](comp47-b.csv)

