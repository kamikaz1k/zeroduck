### keys-mix64 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 523.74 | 762.09 | 466.30 | 1.09× | 1.41× | 4/8 | 8/8 |
| report-Q15-8 | 57.48 | 63.96 | 59.48 | 0.99× | 1.06× | 4/8 | 6/8 |
| composite-sparse | 6.06 | 6.36 | 6.33 | 0.96× | 1.00× | 2/8 | 4/8 |
| composite-one | 19.71 | 16.88 | 21.04 | 0.95× | 0.82× | 3/8 | 0/8 |
| composite-wide | 31.16 | 18.19 | 25.99 | 1.17× | 0.68× | 7/8 | 0/8 |
| composite-hot | 5.58 | 7.15 | 5.62 | 1.02× | 1.29× | 5/8 | 8/8 |
| mix-long | 17.44 | 18.82 | 18.34 | 0.95× | 0.97× | 2/8 | 3/8 |
| mix-both | 15.42 | 10.53 | 17.98 | 0.93× | 0.65× | 2/8 | 0/8 |
| mix-high | 16.21 | 11.62 | 15.83 | 0.99× | 0.68× | 3/8 | 0/8 |
| mix-low | 14.78 | 10.96 | 15.27 | 0.99× | 0.68× | 3/8 | 1/8 |
| mix-dense | 11.29 | 5.62 | 10.80 | 1.03× | 0.51× | 5/8 | 0/8 |

[mixconfirm46](mixconfirm46.csv)

