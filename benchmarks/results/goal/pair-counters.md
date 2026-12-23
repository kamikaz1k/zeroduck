### pair-cache versus pair-radix and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-radix | DuckDB | Candidate | vs pair-radix | vs DuckDB | Wins vs pair-radix | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 23.80 | 16.84 | 9.11 | 2.65× | 1.78× | 9/9 | 9/9 |
| pairs-shuffled | 39.79 | 31.57 | 22.61 | 1.67× | 1.35× | 9/9 | 8/9 |
| report-Q9-8 | 52.35 | 34.34 | 34.16 | 1.57× | 1.11× | 9/9 | 7/9 |
| report-Q11-8 | 15.39 | 14.21 | 13.56 | 1.12× | 1.03× | 7/9 | 5/9 |
| report-Q14-8 | 151.45 | 148.99 | 197.49 | 1.29× | 0.85× | 5/9 | 3/9 |
| report-Q9-100 | 619.85 | 483.15 | 354.18 | 1.55× | 1.35× | 8/9 | 8/9 |
| report-Q11-100 | 147.20 | 144.90 | 108.45 | 1.27× | 1.34× | 7/9 | 8/9 |
| report-Q14-100 | 632.39 | 1235.86 | 800.13 | 0.95× | 1.57× | 3/9 | 9/9 |

[pair-counters](pair-counters.csv)

