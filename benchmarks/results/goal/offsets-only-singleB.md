### offsets-only versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 9.18 | 13.38 | 9.39 | 0.97× | 1.49× | 3/8 | 8/8 |
| report-Q14-8 | 51.33 | 77.46 | 47.33 | 1.02× | 1.58× | 5/8 | 8/8 |
| mix-long | 16.45 | 14.63 | 16.74 | 1.01× | 0.90× | 5/8 | 0/8 |
| mix-many | 16.54 | 11.22 | 16.25 | 1.01× | 0.69× | 4/8 | 0/8 |
| mix-both | 14.94 | 10.33 | 14.96 | 0.99× | 0.67× | 4/8 | 0/8 |
| mix-high | 15.04 | 11.54 | 15.31 | 0.96× | 0.74× | 3/8 | 0/8 |
| mix-low | 18.19 | 13.94 | 25.25 | 0.78× | 0.52× | 1/8 | 1/8 |
| mix-dense | 10.97 | 5.89 | 11.37 | 0.95× | 0.51× | 2/8 | 0/8 |
| composite-hot | 7.53 | 9.43 | 7.32 | 0.99× | 1.36× | 4/8 | 8/8 |
| composite-sparse | 5.37 | 5.97 | 5.37 | 0.99× | 1.11× | 2/8 | 6/8 |
| composite-one | 19.22 | 18.58 | 19.60 | 0.97× | 0.98× | 3/8 | 4/8 |
| composite-wide | 28.70 | 18.77 | 32.81 | 0.94× | 0.62× | 1/8 | 0/8 |
| report-Q15-8 | 55.11 | 62.46 | 49.09 | 1.13× | 1.26× | 7/8 | 8/8 |
| report-Q15-100 | 384.80 | 555.44 | 345.35 | 1.09× | 1.57× | 5/8 | 7/8 |

[solo47-b](solo47-b.csv)

