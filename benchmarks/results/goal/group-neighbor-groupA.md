### group-neighbor versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| taxi-id-group | 7.27 | 23.70 | 7.40 | 0.99× | 3.21× | 4/12 | 12/12 |
| quantity-id-group | 10.39 | 54.94 | 10.80 | 0.97× | 5.10× | 2/12 | 12/12 |
| refresh-id-group | 8.76 | 93.45 | 8.47 | 1.00× | 10.93× | 3/12 | 12/12 |
| region-id-group | 3.97 | 8.12 | 3.98 | 0.99× | 1.97× | 3/12 | 12/12 |
| day-id-group | 2.28 | 53.62 | 2.67 | 0.91× | 21.64× | 1/12 | 12/12 |
| Q8 grouped count | 2.87 | 26.56 | 2.91 | 1.00× | 9.16× | 7/12 | 12/12 |
| pairs-runs | 7.63 | 15.97 | 7.10 | 1.08× | 2.16× | 10/12 | 12/12 |
| pairs-shuffled | 20.39 | 27.18 | 22.03 | 0.93× | 1.26× | 1/12 | 12/12 |
| report-Q9-8 | 26.92 | 35.13 | 27.17 | 1.03× | 1.27× | 8/12 | 12/12 |
| report-Q9-100 | 234.35 | 416.16 | 228.90 | 1.03× | 1.76× | 7/12 | 12/12 |

[group46a](group46a.csv)

