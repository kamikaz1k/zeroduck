### pair-wide versus pair-vm and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-vm | DuckDB | Candidate | vs pair-vm | vs DuckDB | Wins vs pair-vm | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-8 | 54.83 | 36.98 | 96.18 | 0.54× | 0.38× | 1/8 | 0/8 |
| report-Q11-8 | 20.16 | 12.39 | 46.16 | 0.43× | 0.27× | 0/8 | 0/8 |
| report-Q14-8 | 72.28 | 76.46 | 117.00 | 0.61× | 0.67× | 0/8 | 0/8 |
| report-Q15-8 | 69.07 | 59.65 | 106.16 | 0.63× | 0.53× | 0/8 | 0/8 |
| report-Q9-100 | 621.60 | 414.43 | 546.72 | 1.16× | 0.78× | 7/8 | 1/8 |
| report-Q11-100 | 164.28 | 121.56 | 193.81 | 0.80× | 0.61× | 1/8 | 2/8 |
| report-Q14-100 | 749.92 | 865.72 | 639.98 | 1.12× | 1.34× | 7/8 | 6/8 |
| report-Q15-100 | 765.08 | 724.31 | 607.78 | 1.21× | 1.11× | 7/8 | 5/8 |

[pairs-layout](pairs-layout.csv)

