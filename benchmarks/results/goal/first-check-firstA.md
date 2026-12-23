### first-check versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 393.36 | 832.15 | 373.92 | 0.99× | 2.14× | 5/12 | 11/12 |
| report-Q11-100 | 59.53 | 124.61 | 56.82 | 1.02× | 2.36× | 7/12 | 11/12 |
| report-Q9-100 | 215.90 | 404.57 | 214.69 | 1.01× | 1.89× | 7/12 | 12/12 |
| report-Q14-8 | 47.20 | 81.24 | 44.89 | 1.04× | 1.75× | 9/12 | 12/12 |
| report-Q11-8 | 10.17 | 14.75 | 10.65 | 1.02× | 1.48× | 7/12 | 12/12 |
| report-Q9-8 | 25.68 | 31.87 | 26.64 | 0.99× | 1.19× | 6/12 | 12/12 |
| degree-single | 17.83 | 17.07 | 14.96 | 1.21× | 1.17× | 11/12 | 10/12 |
| degree-paired | 19.09 | 17.11 | 17.81 | 1.08× | 0.98× | 7/12 | 2/12 |
| degree-unique | 24.82 | 30.97 | 24.34 | 1.06× | 1.29× | 7/12 | 11/12 |
| degree-common | 12.33 | 16.51 | 11.56 | 1.06× | 1.45× | 9/12 | 12/12 |
| distinct-one | 22.89 | 29.82 | 23.81 | 1.05× | 1.41× | 9/12 | 11/12 |
| distinct-sparse | 5.91 | 5.99 | 5.41 | 1.02× | 1.10× | 7/12 | 11/12 |
| distinct-hot | 9.60 | 18.34 | 10.09 | 0.94× | 1.84× | 4/12 | 12/12 |
| distinct-wide | 10.58 | 20.68 | 12.12 | 0.88× | 1.65× | 5/12 | 12/12 |
| pairs-taxi | 185.80 | 106.94 | 175.60 | 1.03× | 0.61× | 7/12 | 1/12 |
| pairs-shuffled | 21.41 | 28.58 | 21.06 | 1.01× | 1.33× | 6/12 | 12/12 |
| mix-high | 15.86 | 11.01 | 15.54 | 1.03× | 0.69× | 8/12 | 1/12 |
| mix-low | 15.05 | 10.98 | 15.07 | 0.99× | 0.72× | 6/12 | 0/12 |
| report-Q15-8 | 48.33 | 59.26 | 48.16 | 1.00× | 1.24× | 7/12 | 12/12 |
| Q37 URL ranking | 25.98 | 57.09 | 26.32 | 0.99× | 2.13× | 4/12 | 12/12 |

[first48-a](first48-a.csv)

