### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 381.92 | 579.98 | 340.41 | 1.13× | 1.62× | 13/16 | 16/16 |
| report-Q15-8 | 52.31 | 60.86 | 48.52 | 1.10× | 1.22× | 14/16 | 15/16 |
| composite-wide | 29.40 | 19.46 | 27.77 | 0.98× | 0.71× | 6/16 | 2/16 |
| composite-one | 19.09 | 17.35 | 18.74 | 1.01× | 0.92× | 9/16 | 3/16 |
| composite-sparse | 5.59 | 6.10 | 5.90 | 0.95× | 1.06× | 6/16 | 9/16 |
| composite-hot | 7.56 | 9.16 | 7.07 | 1.05× | 1.21× | 10/16 | 14/16 |
| mix-dense | 11.03 | 6.08 | 11.61 | 1.01× | 0.52× | 9/16 | 0/16 |
| mix-low | 17.00 | 11.70 | 16.19 | 1.03× | 0.71× | 10/16 | 2/16 |
| mix-high | 15.12 | 10.80 | 15.24 | 0.97× | 0.70× | 6/16 | 0/16 |
| mix-both | 15.16 | 10.23 | 15.53 | 0.98× | 0.65× | 7/16 | 0/16 |
| mix-many | 16.72 | 11.22 | 16.66 | 1.00× | 0.66× | 9/16 | 0/16 |
| mix-long | 16.15 | 14.85 | 16.10 | 1.00× | 0.94× | 7/16 | 3/16 |
| report-Q14-8 | 48.86 | 75.39 | 48.87 | 1.00× | 1.57× | 8/16 | 15/16 |
| report-Q11-8 | 9.56 | 13.65 | 9.64 | 0.98× | 1.38× | 6/16 | 16/16 |

[solo47-a](solo47-a.csv) · [solo47-b](solo47-b.csv)

