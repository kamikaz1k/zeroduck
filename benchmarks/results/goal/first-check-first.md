### first-check versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 401.36 | 889.28 | 393.01 | 1.00× | 2.17× | 12/24 | 23/24 |
| report-Q11-100 | 52.20 | 122.87 | 51.89 | 1.00× | 2.28× | 12/24 | 23/24 |
| report-Q9-100 | 216.53 | 428.90 | 219.58 | 0.98× | 1.90× | 11/24 | 24/24 |
| report-Q14-8 | 46.27 | 84.99 | 44.00 | 1.05× | 1.76× | 19/24 | 24/24 |
| report-Q11-8 | 9.98 | 14.66 | 10.39 | 1.00× | 1.44× | 12/24 | 24/24 |
| report-Q9-8 | 25.61 | 32.47 | 26.14 | 1.00× | 1.22× | 12/24 | 24/24 |
| degree-single | 17.83 | 17.21 | 15.37 | 1.20× | 1.15× | 22/24 | 21/24 |
| degree-paired | 18.62 | 17.43 | 18.14 | 1.02× | 0.97× | 13/24 | 6/24 |
| degree-unique | 24.23 | 27.26 | 23.07 | 1.08× | 1.19× | 15/24 | 23/24 |
| degree-common | 12.15 | 15.66 | 11.29 | 1.06× | 1.43× | 16/24 | 24/24 |
| distinct-one | 22.27 | 28.90 | 21.84 | 1.05× | 1.26× | 19/24 | 23/24 |
| distinct-sparse | 5.84 | 6.21 | 5.47 | 1.02× | 1.11× | 14/24 | 22/24 |
| distinct-hot | 9.23 | 18.13 | 9.51 | 0.96× | 1.86× | 9/24 | 24/24 |
| distinct-wide | 10.91 | 20.19 | 12.23 | 1.05× | 1.68× | 13/24 | 24/24 |
| pairs-taxi | 176.15 | 103.50 | 173.12 | 1.00× | 0.58× | 11/24 | 1/24 |
| pairs-shuffled | 21.44 | 28.81 | 20.95 | 1.01× | 1.35× | 14/24 | 24/24 |
| mix-high | 16.09 | 11.11 | 15.72 | 1.03× | 0.69× | 16/24 | 1/24 |
| mix-low | 15.29 | 11.11 | 15.82 | 0.99× | 0.73× | 11/24 | 1/24 |
| report-Q15-8 | 48.10 | 59.26 | 48.17 | 1.00× | 1.24× | 13/24 | 24/24 |
| Q37 URL ranking | 25.96 | 58.73 | 26.58 | 0.97× | 2.24× | 8/24 | 24/24 |

[first48-a](first48-a.csv) · [first48-b](first48-b.csv)

