### active-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.70 | 454.26 | 207.97 | 1.03× | 2.06× | 13/20 | 20/20 |
| report-Q11-100 | 52.12 | 116.71 | 54.23 | 0.98× | 2.23× | 8/20 | 20/20 |
| report-Q14-100 | 423.73 | 893.90 | 448.21 | 0.99× | 2.20× | 10/20 | 20/20 |
| report-Q9-8 | 26.26 | 34.22 | 26.37 | 1.00× | 1.26× | 9/20 | 19/20 |
| report-Q11-8 | 8.99 | 13.62 | 9.54 | 0.97× | 1.44× | 8/20 | 20/20 |
| report-Q14-8 | 45.55 | 75.87 | 47.00 | 0.99× | 1.63× | 7/20 | 20/20 |
| pairs-runs | 7.46 | 15.75 | 8.03 | 0.93× | 1.98× | 3/20 | 20/20 |
| pairs-shuffled | 21.40 | 28.22 | 21.02 | 1.02× | 1.36× | 14/20 | 20/20 |
| pairs-taxi | 171.20 | 97.69 | 96.36 | 1.75× | 1.04× | 19/20 | 14/20 |
| pairs-quantity | 672.60 | 642.92 | 714.17 | 0.91× | 0.91× | 6/20 | 8/20 |
| pairs-regions | 26.20 | 19.14 | 20.14 | 1.17× | 0.92× | 17/20 | 6/20 |
| pairs-engine | 24.06 | 47.24 | 22.56 | 0.99× | 1.93× | 10/20 | 20/20 |
| pairs-counter | 16.33 | 33.44 | 16.02 | 0.99× | 2.05× | 7/20 | 20/20 |
| pairs-refresh | 30.24 | 44.73 | 24.12 | 1.30× | 1.74× | 18/20 | 20/20 |
| distinct-wide | 12.82 | 19.42 | 11.14 | 1.03× | 1.85× | 11/20 | 20/20 |
| distinct-sparse | 6.49 | 7.40 | 6.91 | 0.99× | 1.07× | 8/20 | 13/20 |
| distinct-hot | 10.26 | 20.19 | 10.33 | 0.97× | 1.95× | 6/20 | 20/20 |
| users8 | 10.09 | 25.79 | 9.88 | 0.99× | 2.60× | 9/20 | 20/20 |
| distinct-one | 24.48 | 30.67 | 26.06 | 0.99× | 1.17× | 9/20 | 18/20 |
| report-Q15-8 | 50.63 | 67.77 | 51.37 | 1.00× | 1.28× | 10/20 | 20/20 |
| degree-single | 18.67 | 19.22 | 18.74 | 0.98× | 0.94× | 9/20 | 6/20 |
| degree-common | 12.59 | 17.32 | 12.79 | 0.98× | 1.33× | 9/20 | 20/20 |
| degree-unique | 22.95 | 27.17 | 23.07 | 0.98× | 1.18× | 6/20 | 20/20 |

[window48-a](window48-a.csv)

