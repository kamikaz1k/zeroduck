### pair-radix versus pair-addr and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-addr | DuckDB | Candidate | vs pair-addr | vs DuckDB | Wins vs pair-addr | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 80.31 | 29.77 | 25.67 | 2.96× | 1.29× | 4/6 | 4/6 |
| pairs-shuffled | 46.54 | 37.28 | 41.34 | 1.09× | 0.80× | 4/6 | 2/6 |
| report-Q9-8 | 71.94 | 42.42 | 56.49 | 1.27× | 0.75× | 5/6 | 0/6 |
| report-Q11-8 | 27.25 | 17.56 | 17.30 | 1.50× | 1.03× | 6/6 | 3/6 |
| report-Q14-8 | 98.97 | 96.56 | 73.00 | 1.30× | 1.34× | 6/6 | 6/6 |
| report-Q15-8 | 94.23 | 97.69 | 95.96 | 1.28× | 1.07× | 4/6 | 3/6 |
| report-Q9-100 | 1304.60 | 757.46 | 571.44 | 2.00× | 1.21× | 6/6 | 4/6 |
| report-Q11-100 | 194.90 | 144.19 | 135.01 | 1.37× | 1.06× | 5/6 | 4/6 |
| report-Q14-100 | 1926.09 | 2631.46 | 1655.47 | 1.25× | 1.87× | 4/6 | 4/6 |
| report-Q15-100 | 1242.74 | 911.12 | 1421.60 | 0.97× | 0.81× | 3/6 | 1/6 |

[pair-partitions](pair-partitions.csv)

