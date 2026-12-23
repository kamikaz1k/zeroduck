### slots-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 367.42 | 600.49 | 390.99 | 0.97× | 1.61× | 7/20 | 20/20 |
| report-Q14-100 | 385.59 | 839.86 | 407.52 | 0.97× | 2.11× | 8/20 | 20/20 |
| report-Q9-100 | 210.68 | 416.05 | 212.96 | 0.97× | 1.95× | 7/20 | 20/20 |
| report-Q15-8 | 48.61 | 60.69 | 45.72 | 1.08× | 1.30× | 18/20 | 19/20 |
| report-Q14-8 | 46.10 | 75.25 | 46.47 | 1.00× | 1.62× | 8/20 | 19/20 |
| report-Q9-8 | 26.74 | 34.08 | 26.34 | 1.02× | 1.27× | 12/20 | 17/20 |
| mix-high | 20.67 | 14.40 | 21.77 | 0.92× | 0.55× | 7/20 | 0/20 |
| mix-dense | 11.63 | 6.31 | 8.68 | 1.33× | 0.71× | 18/20 | 1/20 |
| mix-low | 16.46 | 11.09 | 19.13 | 0.83× | 0.54× | 2/20 | 0/20 |
| mix-long | 16.26 | 15.68 | 19.03 | 0.86× | 0.82× | 0/20 | 1/20 |
| mix-many | 17.09 | 11.69 | 15.29 | 1.11× | 0.74× | 19/20 | 1/20 |
| mix-both | 15.24 | 10.80 | 17.89 | 0.88× | 0.60× | 3/20 | 2/20 |
| composite-one | 18.98 | 18.96 | 19.14 | 1.00× | 1.00× | 9/20 | 10/20 |
| composite-sparse | 5.17 | 5.87 | 5.08 | 1.01× | 1.16× | 11/20 | 19/20 |
| composite-wide | 26.17 | 18.24 | 45.59 | 0.56× | 0.39× | 0/20 | 0/20 |
| composite-hot | 8.61 | 11.07 | 7.98 | 1.08× | 1.33× | 14/20 | 18/20 |
| distinct-sparse | 6.14 | 7.04 | 6.45 | 0.99× | 1.05× | 10/20 | 15/20 |
| distinct-hot | 9.41 | 19.35 | 9.31 | 1.02× | 2.07× | 11/20 | 20/20 |
| distinct-wide | 9.04 | 17.25 | 9.55 | 0.94× | 1.87× | 7/20 | 20/20 |
| pairs-taxi | 174.38 | 99.10 | 169.66 | 0.99× | 0.57× | 9/20 | 0/20 |
| pairs-runs | 7.74 | 16.10 | 7.56 | 1.02× | 2.15× | 12/20 | 20/20 |
| pairs-shuffled | 21.94 | 30.94 | 21.79 | 1.02× | 1.41× | 12/20 | 20/20 |

[slots48-a](slots48-a.csv)

