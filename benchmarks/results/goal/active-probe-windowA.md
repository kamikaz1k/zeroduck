### active-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.70 | 454.26 | 215.22 | 1.03× | 2.04× | 11/20 | 19/20 |
| report-Q11-100 | 52.12 | 116.71 | 53.11 | 0.98× | 2.27× | 9/20 | 20/20 |
| report-Q14-100 | 423.73 | 893.90 | 410.80 | 1.04× | 2.21× | 12/20 | 19/20 |
| report-Q9-8 | 26.26 | 34.22 | 25.73 | 1.02× | 1.30× | 12/20 | 19/20 |
| report-Q11-8 | 8.99 | 13.62 | 9.55 | 1.01× | 1.44× | 11/20 | 20/20 |
| report-Q14-8 | 45.55 | 75.87 | 46.84 | 0.99× | 1.61× | 6/20 | 19/20 |
| pairs-runs | 7.46 | 15.75 | 8.00 | 0.94× | 1.99× | 4/20 | 20/20 |
| pairs-shuffled | 21.40 | 28.22 | 21.75 | 0.99× | 1.33× | 7/20 | 20/20 |
| pairs-taxi | 171.20 | 97.69 | 95.19 | 1.78× | 1.01× | 19/20 | 11/20 |
| pairs-quantity | 672.60 | 642.92 | 728.15 | 0.93× | 0.96× | 7/20 | 8/20 |
| pairs-regions | 26.20 | 19.14 | 19.63 | 1.14× | 0.92× | 18/20 | 6/20 |
| pairs-engine | 24.06 | 47.24 | 22.35 | 1.02× | 1.93× | 13/20 | 20/20 |
| pairs-counter | 16.33 | 33.44 | 16.63 | 0.97× | 2.04× | 8/20 | 18/20 |
| pairs-refresh | 30.24 | 44.73 | 27.80 | 1.30× | 1.58× | 15/20 | 19/20 |
| distinct-wide | 12.82 | 19.42 | 14.25 | 1.04× | 1.72× | 11/20 | 18/20 |
| distinct-sparse | 6.49 | 7.40 | 6.62 | 0.97× | 1.10× | 8/20 | 14/20 |
| distinct-hot | 10.26 | 20.19 | 9.89 | 1.02× | 2.02× | 12/20 | 20/20 |
| users8 | 10.09 | 25.79 | 9.90 | 1.00× | 2.59× | 10/20 | 20/20 |
| distinct-one | 24.48 | 30.67 | 23.77 | 1.01× | 1.20× | 13/20 | 18/20 |
| report-Q15-8 | 50.63 | 67.77 | 50.69 | 0.98× | 1.23× | 4/20 | 17/20 |
| degree-single | 18.67 | 19.22 | 18.23 | 0.99× | 0.96× | 9/20 | 9/20 |
| degree-common | 12.59 | 17.32 | 12.86 | 0.99× | 1.38× | 9/20 | 19/20 |
| degree-unique | 22.95 | 27.17 | 23.50 | 0.97× | 1.12× | 6/20 | 20/20 |

[window48-a](window48-a.csv)

