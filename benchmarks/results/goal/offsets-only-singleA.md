### offsets-only versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 381.67 | 591.47 | 380.87 | 1.00× | 1.57× | 4/8 | 7/8 |
| report-Q15-8 | 52.18 | 58.63 | 48.34 | 1.06× | 1.21× | 8/8 | 8/8 |
| composite-wide | 30.06 | 19.84 | 29.21 | 1.01× | 0.69× | 4/8 | 0/8 |
| composite-one | 19.00 | 16.86 | 18.61 | 1.03× | 0.90× | 5/8 | 1/8 |
| composite-sparse | 6.35 | 6.95 | 6.35 | 0.91× | 1.06× | 2/8 | 5/8 |
| composite-hot | 7.60 | 8.38 | 7.23 | 1.01× | 1.17× | 4/8 | 7/8 |
| mix-dense | 11.50 | 6.98 | 12.83 | 0.92× | 0.56× | 3/8 | 0/8 |
| mix-low | 16.25 | 11.32 | 17.28 | 0.92× | 0.64× | 3/8 | 0/8 |
| mix-high | 15.12 | 10.17 | 15.23 | 0.97× | 0.67× | 3/8 | 0/8 |
| mix-both | 15.37 | 10.06 | 15.11 | 0.99× | 0.67× | 3/8 | 0/8 |
| mix-many | 16.96 | 10.96 | 16.73 | 0.99× | 0.65× | 4/8 | 0/8 |
| mix-long | 16.00 | 15.65 | 15.91 | 0.99× | 0.99× | 3/8 | 4/8 |
| report-Q14-8 | 47.30 | 75.39 | 46.86 | 0.99× | 1.53× | 3/8 | 7/8 |
| report-Q11-8 | 10.42 | 14.28 | 10.31 | 0.99× | 1.36× | 3/8 | 8/8 |

[solo47-a](solo47-a.csv)

