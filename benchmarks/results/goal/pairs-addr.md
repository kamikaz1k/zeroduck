### pair-addr versus pair-vm and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-vm | DuckDB | Candidate | vs pair-vm | vs DuckDB | Wins vs pair-vm | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-8 | 54.83 | 36.98 | 49.64 | 0.96× | 0.69× | 3/8 | 0/8 |
| report-Q11-8 | 20.16 | 12.39 | 19.53 | 1.03× | 0.63× | 6/8 | 0/8 |
| report-Q14-8 | 72.28 | 76.46 | 71.48 | 1.03× | 1.10× | 6/8 | 6/8 |
| report-Q15-8 | 69.07 | 59.65 | 66.68 | 1.03× | 0.86× | 6/8 | 1/8 |
| report-Q9-100 | 621.60 | 414.43 | 700.79 | 0.95× | 0.61× | 1/8 | 1/8 |
| report-Q11-100 | 164.28 | 121.56 | 143.49 | 1.07× | 0.83× | 8/8 | 2/8 |
| report-Q14-100 | 749.92 | 865.72 | 727.60 | 1.02× | 1.27× | 5/8 | 7/8 |
| report-Q15-100 | 765.08 | 724.31 | 702.34 | 1.10× | 0.86× | 5/8 | 3/8 |

[pairs-layout](pairs-layout.csv)

