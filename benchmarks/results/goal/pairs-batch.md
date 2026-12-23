### pair-batch versus pair-half and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-half | DuckDB | Candidate | vs pair-half | vs DuckDB | Wins vs pair-half | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 23.55 | 22.13 | 22.25 | 1.02× | 1.01× | 5/6 | 4/6 |
| pairs-shuffled | 53.84 | 33.25 | 37.28 | 1.15× | 0.88× | 5/6 | 0/6 |
| report-Q9-8 | 80.69 | 52.48 | 73.24 | 1.16× | 0.69× | 5/6 | 1/6 |
| report-Q11-8 | 35.70 | 20.29 | 48.27 | 0.90× | 0.47× | 3/6 | 0/6 |
| report-Q14-8 | 141.92 | 153.20 | 133.34 | 0.85× | 1.10× | 2/6 | 4/6 |
| report-Q15-8 | 99.97 | 81.12 | 98.87 | 1.01× | 0.83× | 3/6 | 1/6 |
| report-Q9-100 | 838.29 | 604.34 | 936.01 | 0.90× | 0.69× | 2/6 | 2/6 |
| report-Q11-100 | 172.54 | 125.66 | 129.06 | 1.43× | 0.99× | 6/6 | 2/6 |
| report-Q14-100 | 905.42 | 997.50 | 880.19 | 1.08× | 1.17× | 4/6 | 4/6 |
| report-Q15-100 | 757.63 | 576.60 | 688.41 | 1.15× | 0.91× | 5/6 | 1/6 |

[pairs-batch](pairs-batch.csv)

