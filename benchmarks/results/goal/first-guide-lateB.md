### first-guide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 26.03 | 55.84 | 26.09 | 1.01× | 2.12× | 12/20 | 20/20 |
| report-Q15-8 | 55.74 | 78.91 | 62.58 | 1.02× | 1.37× | 11/20 | 15/20 |
| mix-low | 16.80 | 11.56 | 16.38 | 0.97× | 0.67× | 8/20 | 0/20 |
| mix-high | 16.76 | 12.39 | 16.50 | 1.03× | 0.75× | 12/20 | 3/20 |
| pairs-shuffled | 32.46 | 40.35 | 27.71 | 1.13× | 1.42× | 14/20 | 16/20 |
| pairs-taxi | 175.09 | 108.14 | 207.62 | 0.85× | 0.55× | 6/20 | 0/20 |
| distinct-wide | 12.47 | 22.26 | 12.87 | 1.02× | 1.92× | 11/20 | 20/20 |
| distinct-hot | 9.36 | 19.50 | 10.01 | 1.00× | 1.90× | 11/20 | 20/20 |
| distinct-sparse | 6.16 | 7.08 | 6.40 | 0.96× | 1.06× | 7/20 | 14/20 |
| distinct-one | 22.93 | 29.00 | 22.15 | 1.04× | 1.30× | 14/20 | 20/20 |
| degree-common | 12.83 | 17.59 | 13.42 | 0.91× | 1.31× | 7/20 | 20/20 |
| degree-unique | 23.35 | 28.48 | 23.98 | 0.96× | 1.17× | 9/20 | 19/20 |
| degree-paired | 19.45 | 21.69 | 18.46 | 1.06× | 1.14× | 12/20 | 17/20 |
| degree-single | 17.67 | 17.36 | 15.56 | 1.15× | 1.10× | 18/20 | 16/20 |
| report-Q9-8 | 28.87 | 39.22 | 28.24 | 1.00× | 1.38× | 10/20 | 19/20 |
| report-Q11-8 | 9.85 | 13.63 | 10.11 | 0.98× | 1.44× | 9/20 | 19/20 |
| report-Q14-8 | 48.81 | 94.03 | 47.42 | 1.04× | 1.83× | 13/20 | 20/20 |
| report-Q9-100 | 243.39 | 499.54 | 240.15 | 1.10× | 2.17× | 14/20 | 20/20 |
| report-Q11-100 | 51.81 | 118.41 | 49.74 | 1.00× | 2.28× | 9/20 | 20/20 |
| report-Q14-100 | 579.31 | 1775.36 | 699.84 | 0.87× | 2.47× | 9/20 | 18/20 |

[late48-b](late48-b.csv)

