### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 26.03 | 55.84 | 26.34 | 1.01× | 2.13× | 12/20 | 20/20 |
| report-Q15-8 | 55.74 | 78.91 | 63.58 | 1.00× | 1.29× | 10/20 | 12/20 |
| mix-low | 16.80 | 11.56 | 17.58 | 0.96× | 0.67× | 8/20 | 1/20 |
| mix-high | 16.76 | 12.39 | 16.32 | 1.01× | 0.71× | 12/20 | 4/20 |
| pairs-shuffled | 32.46 | 40.35 | 31.31 | 0.97× | 1.38× | 9/20 | 16/20 |
| pairs-taxi | 175.09 | 108.14 | 190.44 | 0.94× | 0.56× | 8/20 | 0/20 |
| distinct-wide | 12.47 | 22.26 | 10.58 | 1.07× | 2.06× | 12/20 | 19/20 |
| distinct-hot | 9.36 | 19.50 | 9.76 | 0.96× | 1.96× | 8/20 | 20/20 |
| distinct-sparse | 6.16 | 7.08 | 6.24 | 1.00× | 1.15× | 10/20 | 15/20 |
| distinct-one | 22.93 | 29.00 | 22.47 | 1.03× | 1.29× | 12/20 | 18/20 |
| degree-common | 12.83 | 17.59 | 12.95 | 0.97× | 1.36× | 10/20 | 20/20 |
| degree-unique | 23.35 | 28.48 | 23.62 | 0.98× | 1.17× | 9/20 | 17/20 |
| degree-paired | 19.45 | 21.69 | 19.21 | 1.02× | 1.16× | 12/20 | 16/20 |
| degree-single | 17.67 | 17.36 | 15.54 | 1.17× | 1.14× | 20/20 | 18/20 |
| report-Q9-8 | 28.87 | 39.22 | 31.78 | 0.97× | 1.33× | 8/20 | 16/20 |
| report-Q11-8 | 9.85 | 13.63 | 9.75 | 0.95× | 1.39× | 8/20 | 17/20 |
| report-Q14-8 | 48.81 | 94.03 | 48.11 | 1.04× | 1.98× | 13/20 | 19/20 |
| report-Q9-100 | 243.39 | 499.54 | 243.63 | 1.01× | 1.93× | 11/20 | 20/20 |
| report-Q11-100 | 51.81 | 118.41 | 52.41 | 1.01× | 2.24× | 11/20 | 19/20 |
| report-Q14-100 | 579.31 | 1775.36 | 731.62 | 0.94× | 2.53× | 8/20 | 19/20 |

[late48-b](late48-b.csv)

