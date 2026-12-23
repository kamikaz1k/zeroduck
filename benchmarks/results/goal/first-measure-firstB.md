### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.96 | 60.44 | 26.57 | 0.99× | 2.24× | 5/12 | 12/12 |
| report-Q15-8 | 48.03 | 59.42 | 49.32 | 0.98× | 1.21× | 3/12 | 12/12 |
| mix-low | 15.93 | 12.50 | 15.45 | 1.02× | 0.73× | 7/12 | 1/12 |
| mix-high | 16.58 | 11.38 | 16.98 | 0.95× | 0.68× | 5/12 | 0/12 |
| pairs-shuffled | 21.48 | 28.81 | 21.13 | 1.02× | 1.35× | 7/12 | 12/12 |
| pairs-taxi | 161.19 | 99.59 | 171.55 | 0.93× | 0.58× | 2/12 | 0/12 |
| distinct-wide | 12.26 | 19.61 | 10.26 | 1.07× | 1.87× | 7/12 | 12/12 |
| distinct-hot | 9.21 | 17.85 | 9.60 | 0.94× | 1.81× | 4/12 | 12/12 |
| distinct-sparse | 5.69 | 6.40 | 5.65 | 1.00× | 1.11× | 6/12 | 11/12 |
| distinct-one | 22.27 | 27.03 | 22.10 | 1.04× | 1.24× | 8/12 | 11/12 |
| degree-common | 11.93 | 14.97 | 13.38 | 0.90× | 1.11× | 3/12 | 12/12 |
| degree-unique | 23.87 | 25.38 | 22.39 | 1.01× | 1.12× | 7/12 | 11/12 |
| degree-paired | 18.16 | 17.58 | 17.85 | 1.01× | 0.99× | 7/12 | 5/12 |
| degree-single | 18.19 | 17.53 | 15.04 | 1.15× | 1.17× | 11/12 | 11/12 |
| report-Q9-8 | 25.43 | 32.96 | 25.82 | 0.98× | 1.23× | 4/12 | 12/12 |
| report-Q11-8 | 9.91 | 14.43 | 10.07 | 1.00× | 1.42× | 7/12 | 12/12 |
| report-Q14-8 | 46.27 | 89.97 | 43.89 | 1.06× | 1.87× | 10/12 | 12/12 |
| report-Q9-100 | 216.53 | 455.79 | 212.44 | 0.97× | 2.05× | 5/12 | 12/12 |
| report-Q11-100 | 51.09 | 119.47 | 52.48 | 0.98× | 2.31× | 3/12 | 12/12 |
| report-Q14-100 | 412.05 | 917.42 | 362.15 | 1.12× | 2.44× | 10/12 | 12/12 |

[first48-b](first48-b.csv)

