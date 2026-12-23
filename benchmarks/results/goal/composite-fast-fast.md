### composite-fast versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 398.46 | 612.44 | 406.98 | 1.01× | 1.54× | 10/20 | 19/20 |
| report-Q15-8 | 52.35 | 61.66 | 58.02 | 1.00× | 1.11× | 10/20 | 14/20 |
| composite-wide | 25.05 | 17.80 | 24.82 | 0.99× | 0.71× | 10/20 | 1/20 |
| composite-one | 20.20 | 18.86 | 21.59 | 0.99× | 0.93× | 9/20 | 6/20 |
| composite-sparse | 5.44 | 6.10 | 5.18 | 1.06× | 1.19× | 14/20 | 19/20 |
| composite-hot | 6.04 | 7.48 | 5.93 | 0.99× | 1.27× | 9/20 | 20/20 |
| mix-dense | 10.46 | 5.46 | 10.64 | 0.98× | 0.49× | 7/20 | 0/20 |
| mix-low | 15.27 | 11.26 | 15.58 | 0.98× | 0.71× | 8/20 | 2/20 |
| mix-high | 16.24 | 11.26 | 16.76 | 0.94× | 0.64× | 6/20 | 0/20 |
| mix-both | 16.82 | 10.47 | 18.13 | 0.98× | 0.66× | 8/20 | 1/20 |
| mix-many | 18.32 | 12.78 | 18.23 | 0.96× | 0.64× | 8/20 | 0/20 |
| mix-long | 17.11 | 17.70 | 17.25 | 1.00× | 1.03× | 10/20 | 11/20 |
| report-Q14-8 | 48.54 | 78.63 | 48.92 | 1.00× | 1.57× | 9/20 | 19/20 |
| report-Q11-8 | 9.50 | 12.72 | 9.79 | 0.96× | 1.34× | 6/20 | 20/20 |

[comp47-a](comp47-a.csv) · [comp47-b](comp47-b.csv)

