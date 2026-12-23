### pair-gate versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 260.75 | 398.35 | 295.46 | 0.87× | 1.47× | 2/6 | 5/6 |
| report-Q11-100 | 152.05 | 178.37 | 144.14 | 0.83× | 1.22× | 2/6 | 4/6 |
| report-Q14-100 | 535.63 | 1021.08 | 756.41 | 0.81× | 1.17× | 1/6 | 5/6 |
| report-Q15-100 | 543.89 | 551.80 | 671.26 | 0.87× | 0.84× | 2/6 | 2/6 |
| Q6 distinct phrases | 291.13 | 388.21 | 308.74 | 0.99× | 1.36× | 3/6 | 6/6 |
| Q13 phrase ranking | 363.71 | 446.84 | 319.73 | 1.07× | 1.28× | 4/6 | 4/6 |
| report-Q9-8 | 33.37 | 35.49 | 33.23 | 1.03× | 1.04× | 4/6 | 4/6 |
| report-Q11-8 | 11.73 | 13.13 | 12.17 | 0.99× | 1.12× | 2/6 | 4/6 |
| report-Q14-8 | 60.59 | 74.40 | 58.55 | 1.01× | 1.25× | 5/6 | 6/6 |
| report-Q15-8 | 63.72 | 60.38 | 62.79 | 1.06× | 0.97× | 5/6 | 2/6 |
| composite-hot | 7.25 | 10.05 | 7.12 | 1.01× | 1.41× | 3/6 | 6/6 |
| composite-one | 56.77 | 30.46 | 76.10 | 0.67× | 0.47× | 2/6 | 1/6 |
| composite-wide | 48.44 | 22.57 | 29.22 | 1.33× | 0.63× | 4/6 | 1/6 |
| composite-sparse | 29.92 | 21.64 | 67.94 | 0.88× | 0.35× | 3/6 | 2/6 |
| pairs-runs | 35.70 | 68.14 | 48.42 | 0.90× | 1.34× | 2/6 | 4/6 |
| pairs-shuffled | 280.14 | 96.38 | 90.24 | 3.52× | 1.26× | 5/6 | 3/6 |
| distinct-one | 100.50 | 42.86 | 53.92 | 1.58× | 0.87× | 3/6 | 2/6 |
| distinct-sparse | 10.67 | 8.14 | 11.41 | 0.90× | 0.72× | 2/6 | 1/6 |
| distinct-wide | 16.48 | 21.85 | 19.64 | 0.88× | 1.12× | 1/6 | 5/6 |
| distinct-hot | 10.77 | 20.62 | 11.90 | 0.91× | 1.73× | 2/6 | 5/6 |

[gate-pair](gate-pair.csv)

