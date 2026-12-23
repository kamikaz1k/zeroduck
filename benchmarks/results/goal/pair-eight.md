### pair-vm versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-8 | 55.47 | 33.37 | 50.22 | 1.10× | 0.61× | 8/9 | 1/9 |
| report-Q11-8 | 25.77 | 12.63 | 20.52 | 1.18× | 0.62× | 8/9 | 0/9 |
| report-Q14-8 | 86.74 | 72.32 | 71.93 | 1.20× | 0.98× | 9/9 | 4/9 |
| report-Q15-8 | 93.48 | 59.78 | 73.96 | 1.17× | 0.80× | 8/9 | 1/9 |
| members-models-8 | 1.08 | 7.18 | 1.09 | 1.02× | 6.44× | 5/9 | 9/9 |
| members-2-8 | 22.71 | 34.30 | 22.50 | 0.99× | 1.49× | 4/9 | 9/9 |
| members-8-8 | 18.35 | 38.33 | 18.60 | 0.99× | 2.07× | 2/9 | 9/9 |
| members-64-8 | 18.58 | 38.90 | 19.02 | 0.98× | 2.06× | 1/9 | 9/9 |
| members-512-8 | 26.58 | 42.68 | 26.82 | 0.99× | 1.59× | 2/9 | 9/9 |
| members-4096-8 | 623.82 | 84.82 | 636.59 | 1.02× | 0.14× | 7/9 | 0/9 |

[pair-eight](pair-eight.csv)

