### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 393.36 | 832.15 | 370.70 | 1.06× | 2.26× | 7/12 | 11/12 |
| report-Q11-100 | 59.53 | 124.61 | 53.50 | 1.02× | 2.34× | 7/12 | 12/12 |
| report-Q9-100 | 215.90 | 404.57 | 212.25 | 1.00× | 1.91× | 6/12 | 12/12 |
| report-Q14-8 | 47.20 | 81.24 | 44.23 | 1.05× | 1.73× | 10/12 | 12/12 |
| report-Q11-8 | 10.17 | 14.75 | 10.09 | 0.98× | 1.45× | 5/12 | 12/12 |
| report-Q9-8 | 25.68 | 31.87 | 26.23 | 0.97× | 1.21× | 4/12 | 11/12 |
| degree-single | 17.83 | 17.07 | 15.46 | 1.21× | 1.16× | 11/12 | 11/12 |
| degree-paired | 19.09 | 17.11 | 18.62 | 0.99× | 0.97× | 5/12 | 1/12 |
| degree-unique | 24.82 | 30.97 | 24.42 | 0.98× | 1.16× | 6/12 | 9/12 |
| degree-common | 12.33 | 16.51 | 13.35 | 0.88× | 1.29× | 4/12 | 12/12 |
| distinct-one | 22.89 | 29.82 | 25.12 | 1.02× | 1.23× | 7/12 | 11/12 |
| distinct-sparse | 5.91 | 5.99 | 5.56 | 1.02× | 1.08× | 9/12 | 10/12 |
| distinct-hot | 9.60 | 18.34 | 9.86 | 0.94× | 1.88× | 2/12 | 12/12 |
| distinct-wide | 10.58 | 20.68 | 12.56 | 1.01× | 1.75× | 6/12 | 12/12 |
| pairs-taxi | 185.80 | 106.94 | 186.98 | 1.02× | 0.57× | 7/12 | 0/12 |
| pairs-shuffled | 21.41 | 28.58 | 20.96 | 1.01× | 1.34× | 7/12 | 12/12 |
| mix-high | 15.86 | 11.01 | 15.84 | 1.01× | 0.67× | 7/12 | 0/12 |
| mix-low | 15.05 | 10.98 | 15.32 | 0.99× | 0.72× | 4/12 | 0/12 |
| report-Q15-8 | 48.33 | 59.26 | 48.42 | 0.99× | 1.22× | 6/12 | 11/12 |
| Q37 URL ranking | 25.98 | 57.09 | 26.20 | 1.01× | 2.17× | 7/12 | 12/12 |

[first48-a](first48-a.csv)

