### slots-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 367.42 | 600.49 | 382.30 | 0.96× | 1.55× | 8/20 | 20/20 |
| report-Q14-100 | 385.59 | 839.86 | 399.15 | 1.00× | 2.07× | 10/20 | 20/20 |
| report-Q9-100 | 210.68 | 416.05 | 232.53 | 0.91× | 1.77× | 4/20 | 19/20 |
| report-Q15-8 | 48.61 | 60.69 | 46.11 | 1.07× | 1.28× | 17/20 | 20/20 |
| report-Q14-8 | 46.10 | 75.25 | 46.89 | 0.99× | 1.61× | 8/20 | 20/20 |
| report-Q9-8 | 26.74 | 34.08 | 26.92 | 1.01× | 1.31× | 11/20 | 20/20 |
| mix-high | 20.67 | 14.40 | 15.42 | 1.32× | 0.82× | 16/20 | 5/20 |
| mix-dense | 11.63 | 6.31 | 10.77 | 1.07× | 0.57× | 13/20 | 0/20 |
| mix-low | 16.46 | 11.09 | 13.25 | 1.24× | 0.82× | 19/20 | 2/20 |
| mix-long | 16.26 | 15.68 | 12.73 | 1.26× | 1.23× | 20/20 | 18/20 |
| mix-many | 17.09 | 11.69 | 13.41 | 1.26× | 0.84× | 20/20 | 2/20 |
| mix-both | 15.24 | 10.80 | 12.80 | 1.20× | 0.81× | 19/20 | 3/20 |
| composite-one | 18.98 | 18.96 | 19.87 | 0.94× | 0.96× | 7/20 | 7/20 |
| composite-sparse | 5.17 | 5.87 | 5.15 | 0.99× | 1.12× | 9/20 | 17/20 |
| composite-wide | 26.17 | 18.24 | 22.10 | 1.16× | 0.81× | 17/20 | 0/20 |
| composite-hot | 8.61 | 11.07 | 7.80 | 1.09× | 1.28× | 13/20 | 17/20 |
| distinct-sparse | 6.14 | 7.04 | 6.07 | 1.01× | 1.15× | 10/20 | 16/20 |
| distinct-hot | 9.41 | 19.35 | 9.43 | 1.00× | 2.00× | 9/20 | 20/20 |
| distinct-wide | 9.04 | 17.25 | 10.88 | 0.88× | 1.66× | 4/20 | 20/20 |
| pairs-taxi | 174.38 | 99.10 | 170.58 | 0.97× | 0.56× | 7/20 | 0/20 |
| pairs-runs | 7.74 | 16.10 | 7.47 | 1.02× | 2.15× | 13/20 | 20/20 |
| pairs-shuffled | 21.94 | 30.94 | 22.22 | 0.99× | 1.36× | 8/20 | 19/20 |

[slots48-a](slots48-a.csv)

