### offsets-only versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 381.92 | 579.98 | 347.20 | 1.07× | 1.57× | 9/16 | 14/16 |
| report-Q15-8 | 52.31 | 60.86 | 48.87 | 1.08× | 1.23× | 15/16 | 16/16 |
| composite-wide | 29.40 | 19.46 | 30.62 | 0.99× | 0.67× | 5/16 | 0/16 |
| composite-one | 19.09 | 17.35 | 19.33 | 1.01× | 0.92× | 8/16 | 5/16 |
| composite-sparse | 5.59 | 6.10 | 5.65 | 0.98× | 1.11× | 4/16 | 11/16 |
| composite-hot | 7.56 | 9.16 | 7.23 | 0.99× | 1.27× | 8/16 | 15/16 |
| mix-dense | 11.03 | 6.08 | 12.26 | 0.93× | 0.51× | 5/16 | 0/16 |
| mix-low | 17.00 | 11.70 | 24.63 | 0.85× | 0.58× | 4/16 | 1/16 |
| mix-high | 15.12 | 10.80 | 15.31 | 0.97× | 0.69× | 6/16 | 0/16 |
| mix-both | 15.16 | 10.23 | 15.11 | 0.99× | 0.67× | 7/16 | 0/16 |
| mix-many | 16.72 | 11.22 | 16.41 | 1.01× | 0.68× | 8/16 | 0/16 |
| mix-long | 16.15 | 14.85 | 15.93 | 1.00× | 0.93× | 8/16 | 4/16 |
| report-Q14-8 | 48.86 | 75.39 | 46.97 | 1.00× | 1.56× | 8/16 | 15/16 |
| report-Q11-8 | 9.56 | 13.65 | 9.78 | 0.98× | 1.43× | 6/16 | 16/16 |

[solo47-a](solo47-a.csv) · [solo47-b](solo47-b.csv)

