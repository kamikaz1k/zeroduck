### first-check versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.96 | 60.44 | 26.70 | 0.97× | 2.29× | 4/12 | 12/12 |
| report-Q15-8 | 48.03 | 59.42 | 48.20 | 1.00× | 1.23× | 6/12 | 12/12 |
| mix-low | 15.93 | 12.50 | 16.65 | 0.99× | 0.77× | 5/12 | 1/12 |
| mix-high | 16.58 | 11.38 | 16.25 | 1.03× | 0.70× | 8/12 | 0/12 |
| pairs-shuffled | 21.48 | 28.81 | 20.92 | 1.01× | 1.39× | 8/12 | 12/12 |
| pairs-taxi | 161.19 | 99.59 | 169.46 | 0.96× | 0.57× | 4/12 | 0/12 |
| distinct-wide | 12.26 | 19.61 | 12.37 | 1.10× | 1.71× | 8/12 | 12/12 |
| distinct-hot | 9.21 | 17.85 | 9.15 | 0.97× | 1.88× | 5/12 | 12/12 |
| distinct-sparse | 5.69 | 6.40 | 5.54 | 1.02× | 1.15× | 7/12 | 11/12 |
| distinct-one | 22.27 | 27.03 | 21.54 | 1.07× | 1.25× | 10/12 | 12/12 |
| degree-common | 11.93 | 14.97 | 10.84 | 1.07× | 1.40× | 7/12 | 12/12 |
| degree-unique | 23.87 | 25.38 | 22.66 | 1.08× | 1.16× | 8/12 | 12/12 |
| degree-paired | 18.16 | 17.58 | 18.27 | 1.00× | 0.96× | 6/12 | 4/12 |
| degree-single | 18.19 | 17.53 | 15.59 | 1.17× | 1.15× | 11/12 | 11/12 |
| report-Q9-8 | 25.43 | 32.96 | 25.63 | 1.00× | 1.28× | 6/12 | 12/12 |
| report-Q11-8 | 9.91 | 14.43 | 10.18 | 0.96× | 1.41× | 5/12 | 12/12 |
| report-Q14-8 | 46.27 | 89.97 | 43.52 | 1.06× | 1.96× | 10/12 | 12/12 |
| report-Q9-100 | 216.53 | 455.79 | 224.47 | 0.96× | 1.97× | 4/12 | 12/12 |
| report-Q11-100 | 51.09 | 119.47 | 51.25 | 0.98× | 2.28× | 5/12 | 12/12 |
| report-Q14-100 | 412.05 | 917.42 | 422.87 | 1.09× | 2.28× | 7/12 | 12/12 |

[first48-b](first48-b.csv)

