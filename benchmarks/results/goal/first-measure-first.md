### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 401.36 | 889.28 | 367.40 | 1.10× | 2.29× | 17/24 | 23/24 |
| report-Q11-100 | 52.20 | 122.87 | 52.60 | 0.99× | 2.33× | 10/24 | 24/24 |
| report-Q9-100 | 216.53 | 428.90 | 212.41 | 0.97× | 1.94× | 11/24 | 24/24 |
| report-Q14-8 | 46.27 | 84.99 | 44.04 | 1.05× | 1.78× | 20/24 | 24/24 |
| report-Q11-8 | 9.98 | 14.66 | 10.07 | 0.99× | 1.42× | 12/24 | 24/24 |
| report-Q9-8 | 25.61 | 32.47 | 26.01 | 0.98× | 1.22× | 8/24 | 23/24 |
| degree-single | 17.83 | 17.21 | 15.08 | 1.16× | 1.17× | 22/24 | 22/24 |
| degree-paired | 18.62 | 17.43 | 18.24 | 1.01× | 0.98× | 12/24 | 6/24 |
| degree-unique | 24.23 | 27.26 | 22.77 | 1.00× | 1.12× | 13/24 | 20/24 |
| degree-common | 12.15 | 15.66 | 13.36 | 0.90× | 1.21× | 7/24 | 24/24 |
| distinct-one | 22.27 | 28.90 | 23.12 | 1.03× | 1.23× | 15/24 | 22/24 |
| distinct-sparse | 5.84 | 6.21 | 5.56 | 1.01× | 1.10× | 15/24 | 21/24 |
| distinct-hot | 9.23 | 18.13 | 9.69 | 0.94× | 1.85× | 6/24 | 24/24 |
| distinct-wide | 10.91 | 20.19 | 11.79 | 1.05× | 1.78× | 13/24 | 24/24 |
| pairs-taxi | 176.15 | 103.50 | 174.71 | 0.94× | 0.58× | 9/24 | 0/24 |
| pairs-shuffled | 21.44 | 28.81 | 21.01 | 1.01× | 1.34× | 14/24 | 24/24 |
| mix-high | 16.09 | 11.11 | 16.47 | 1.00× | 0.67× | 12/24 | 0/24 |
| mix-low | 15.29 | 11.11 | 15.32 | 0.99× | 0.72× | 11/24 | 1/24 |
| report-Q15-8 | 48.10 | 59.26 | 48.63 | 0.99× | 1.21× | 9/24 | 23/24 |
| Q37 URL ranking | 25.96 | 58.73 | 26.38 | 1.00× | 2.19× | 12/24 | 24/24 |

[first48-a](first48-a.csv) · [first48-b](first48-b.csv)

