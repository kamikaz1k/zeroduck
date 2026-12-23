### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.18 | 59.34 | 48.86 | 1.00× | 1.21× | 11/20 | 20/20 |
| distinct-one | 24.78 | 34.66 | 24.20 | 1.03× | 1.29× | 12/20 | 19/20 |
| users8 | 9.28 | 23.94 | 9.31 | 0.98× | 2.52× | 7/20 | 20/20 |
| distinct-hot | 9.98 | 20.22 | 9.31 | 1.02× | 2.04× | 11/20 | 20/20 |
| distinct-sparse | 5.96 | 6.82 | 6.05 | 1.00× | 1.16× | 10/20 | 17/20 |
| distinct-wide | 10.02 | 17.11 | 8.69 | 1.14× | 1.97× | 14/20 | 20/20 |
| pairs-refresh | 25.14 | 35.19 | 23.42 | 1.07× | 1.43× | 16/20 | 20/20 |
| pairs-counter | 15.80 | 31.36 | 15.46 | 1.02× | 2.02× | 14/20 | 20/20 |
| pairs-engine | 21.70 | 38.39 | 20.00 | 1.08× | 1.89× | 15/20 | 20/20 |
| pairs-regions | 22.29 | 18.74 | 21.29 | 1.06× | 0.83× | 16/20 | 1/20 |
| pairs-quantity | 619.50 | 616.57 | 606.09 | 0.93× | 0.95× | 9/20 | 9/20 |
| pairs-taxi | 171.91 | 105.40 | 170.21 | 1.05× | 0.61× | 12/20 | 0/20 |
| pairs-shuffled | 22.44 | 37.16 | 21.94 | 1.08× | 1.50× | 15/20 | 19/20 |
| pairs-runs | 7.59 | 16.61 | 7.34 | 1.03× | 2.25× | 14/20 | 20/20 |
| report-Q14-8 | 46.17 | 79.05 | 47.12 | 0.99× | 1.67× | 9/20 | 20/20 |
| report-Q11-8 | 10.76 | 16.40 | 10.69 | 0.98× | 1.56× | 9/20 | 18/20 |
| report-Q9-8 | 25.95 | 32.73 | 25.73 | 1.01× | 1.27× | 11/20 | 20/20 |
| report-Q14-100 | 437.17 | 1234.26 | 435.73 | 0.91× | 2.35× | 8/20 | 19/20 |
| report-Q11-100 | 51.40 | 117.67 | 49.80 | 1.03× | 2.28× | 12/20 | 19/20 |
| report-Q9-100 | 246.77 | 432.13 | 203.26 | 1.12× | 2.11× | 17/20 | 20/20 |

[stamp48-b](stamp48-b.csv)

