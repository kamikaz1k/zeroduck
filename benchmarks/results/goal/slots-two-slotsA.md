### slots-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 367.42 | 600.49 | 374.51 | 1.00× | 1.57× | 10/20 | 19/20 |
| report-Q14-100 | 385.59 | 839.86 | 385.10 | 1.00× | 2.16× | 9/20 | 20/20 |
| report-Q9-100 | 210.68 | 416.05 | 216.00 | 0.99× | 1.88× | 8/20 | 20/20 |
| report-Q15-8 | 48.61 | 60.69 | 45.69 | 1.08× | 1.30× | 19/20 | 20/20 |
| report-Q14-8 | 46.10 | 75.25 | 46.39 | 0.99× | 1.63× | 9/20 | 19/20 |
| report-Q9-8 | 26.74 | 34.08 | 26.60 | 1.01× | 1.25× | 11/20 | 19/20 |
| mix-high | 20.67 | 14.40 | 16.95 | 1.35× | 0.83× | 16/20 | 3/20 |
| mix-dense | 11.63 | 6.31 | 9.67 | 1.20× | 0.65× | 17/20 | 0/20 |
| mix-low | 16.46 | 11.09 | 12.72 | 1.27× | 0.87× | 20/20 | 2/20 |
| mix-long | 16.26 | 15.68 | 12.73 | 1.24× | 1.21× | 20/20 | 18/20 |
| mix-many | 17.09 | 11.69 | 12.71 | 1.34× | 0.87× | 19/20 | 5/20 |
| mix-both | 15.24 | 10.80 | 12.41 | 1.27× | 0.83× | 19/20 | 3/20 |
| composite-one | 18.98 | 18.96 | 20.03 | 0.98× | 0.99× | 6/20 | 8/20 |
| composite-sparse | 5.17 | 5.87 | 5.07 | 1.01× | 1.17× | 11/20 | 18/20 |
| composite-wide | 26.17 | 18.24 | 31.75 | 0.82× | 0.56× | 0/20 | 0/20 |
| composite-hot | 8.61 | 11.07 | 7.87 | 1.04× | 1.21× | 11/20 | 17/20 |
| distinct-sparse | 6.14 | 7.04 | 6.11 | 1.01× | 1.12× | 11/20 | 17/20 |
| distinct-hot | 9.41 | 19.35 | 9.24 | 1.02× | 2.02× | 11/20 | 20/20 |
| distinct-wide | 9.04 | 17.25 | 9.02 | 0.99× | 1.96× | 9/20 | 20/20 |
| pairs-taxi | 174.38 | 99.10 | 157.65 | 1.08× | 0.59× | 13/20 | 0/20 |
| pairs-runs | 7.74 | 16.10 | 7.42 | 1.01× | 2.16× | 11/20 | 20/20 |
| pairs-shuffled | 21.94 | 30.94 | 21.74 | 1.01× | 1.43× | 13/20 | 20/20 |

[slots48-a](slots48-a.csv)

