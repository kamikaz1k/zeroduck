### dict-direct versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 118.62 | 243.74 | 100.97 | 1.10× | 2.60× | 5/9 | 8/9 |
| report-Q11-8 | 18.63 | 19.78 | 14.50 | 1.16× | 1.38× | 5/9 | 7/9 |
| composite-one | 32.36 | 22.23 | 27.04 | 1.00× | 0.79× | 5/9 | 1/9 |
| composite-wide | 37.25 | 23.56 | 41.17 | 1.07× | 0.59× | 6/9 | 0/9 |
| composite-sparse | 10.56 | 7.92 | 9.55 | 1.18× | 0.97× | 8/9 | 3/9 |
| composite-hot | 5.77 | 7.61 | 5.73 | 1.00× | 1.31× | 5/9 | 9/9 |
| distinct-one | 23.12 | 28.23 | 23.89 | 0.97× | 1.21× | 2/9 | 8/9 |
| distinct-sparse | 11.02 | 7.59 | 8.15 | 1.05× | 0.82× | 6/9 | 0/9 |
| distinct-hot | 12.17 | 22.02 | 11.77 | 1.05× | 1.80× | 6/9 | 9/9 |
| distinct-wide | 16.35 | 21.98 | 16.68 | 0.92× | 1.30× | 3/9 | 9/9 |
| report-Q14-8 | 63.22 | 104.58 | 59.51 | 1.05× | 1.65× | 6/9 | 9/9 |
| report-Q15-8 | 55.00 | 57.55 | 54.49 | 0.99× | 1.06× | 3/9 | 8/9 |
| report-Q14-100 | 622.53 | 1176.58 | 647.97 | 0.96× | 1.70× | 4/9 | 9/9 |
| report-Q15-100 | 611.60 | 669.32 | 582.97 | 0.81× | 1.26× | 3/9 | 5/9 |

[direct-dict](direct-dict.csv)

