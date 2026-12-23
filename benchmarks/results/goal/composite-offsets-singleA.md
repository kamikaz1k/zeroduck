### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 381.67 | 591.47 | 337.99 | 1.13× | 1.64× | 7/8 | 8/8 |
| report-Q15-8 | 52.18 | 58.63 | 47.66 | 1.10× | 1.22× | 7/8 | 7/8 |
| composite-wide | 30.06 | 19.84 | 26.22 | 1.15× | 0.72× | 5/8 | 2/8 |
| composite-one | 19.00 | 16.86 | 17.85 | 1.06× | 0.91× | 5/8 | 1/8 |
| composite-sparse | 6.35 | 6.95 | 7.22 | 0.95× | 1.01× | 3/8 | 4/8 |
| composite-hot | 7.60 | 8.38 | 7.07 | 1.07× | 1.20× | 5/8 | 7/8 |
| mix-dense | 11.50 | 6.98 | 13.48 | 0.88× | 0.49× | 2/8 | 0/8 |
| mix-low | 16.25 | 11.32 | 16.07 | 1.01× | 0.72× | 5/8 | 0/8 |
| mix-high | 15.12 | 10.17 | 15.30 | 1.00× | 0.70× | 4/8 | 0/8 |
| mix-both | 15.37 | 10.06 | 16.00 | 0.97× | 0.65× | 3/8 | 0/8 |
| mix-many | 16.96 | 10.96 | 16.70 | 1.01× | 0.64× | 5/8 | 0/8 |
| mix-long | 16.00 | 15.65 | 16.17 | 0.99× | 0.95× | 3/8 | 2/8 |
| report-Q14-8 | 47.30 | 75.39 | 48.68 | 0.98× | 1.54× | 3/8 | 8/8 |
| report-Q11-8 | 10.42 | 14.28 | 10.51 | 0.93× | 1.29× | 2/8 | 8/8 |

[solo47-a](solo47-a.csv)

