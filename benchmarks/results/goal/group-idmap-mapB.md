### group-idmap versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 323.08 | 557.86 | 310.99 | 0.99× | 1.88× | 4/8 | 7/8 |
| report-Q9-8 | 48.60 | 42.63 | 38.90 | 1.13× | 1.11× | 4/8 | 6/8 |
| pairs-refresh | 48.23 | 55.69 | 48.80 | 0.97× | 1.21× | 4/8 | 6/8 |
| pairs-counter | 44.57 | 61.54 | 29.48 | 1.62× | 2.13× | 6/8 | 7/8 |
| pairs-engine | 33.75 | 45.46 | 29.34 | 0.99× | 1.60× | 3/8 | 8/8 |
| pairs-regions | 26.79 | 21.94 | 25.60 | 1.06× | 0.88× | 5/8 | 0/8 |
| pairs-quantity | 936.03 | 1237.28 | 1132.55 | 0.86× | 0.87× | 3/8 | 3/8 |
| pairs-taxi | 256.56 | 134.37 | 243.51 | 0.97× | 0.60× | 3/8 | 0/8 |
| pairs-shuffled | 29.50 | 38.73 | 30.69 | 1.10× | 1.34× | 5/8 | 7/8 |
| pairs-runs | 7.98 | 18.11 | 7.99 | 1.00× | 2.32× | 4/8 | 8/8 |

[idmap46b](idmap46b.csv)

