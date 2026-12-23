### offset-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 430.47 | 970.52 | 408.33 | 0.98× | 2.27× | 11/24 | 24/24 |
| report-Q15-100 | 363.12 | 616.05 | 363.23 | 0.98× | 1.67× | 9/24 | 22/24 |
| Q6 distinct phrases | 243.94 | 380.44 | 256.92 | 0.98× | 1.55× | 10/24 | 24/24 |
| Q13 phrase ranking | 267.37 | 445.77 | 261.70 | 1.04× | 1.67× | 15/24 | 22/24 |
| report-Q11-100 | 54.46 | 126.41 | 53.43 | 1.02× | 2.44× | 14/24 | 24/24 |
| report-Q14-8 | 46.12 | 79.16 | 46.81 | 0.99× | 1.69× | 11/24 | 23/24 |
| report-Q15-8 | 51.12 | 62.62 | 49.77 | 1.03× | 1.25× | 15/24 | 22/24 |
| mix-high | 16.64 | 11.42 | 16.95 | 0.97× | 0.65× | 11/24 | 2/24 |
| mix-dense | 10.99 | 5.68 | 11.02 | 1.00× | 0.53× | 12/24 | 0/24 |
| mix-low | 15.08 | 10.78 | 15.46 | 0.99× | 0.70× | 11/24 | 1/24 |
| mix-long | 19.55 | 19.04 | 20.05 | 0.98× | 0.95× | 10/24 | 7/24 |
| mix-many | 16.79 | 11.05 | 17.01 | 1.00× | 0.64× | 13/24 | 0/24 |
| mix-both | 15.06 | 9.75 | 15.14 | 1.00× | 0.63× | 13/24 | 0/24 |
| composite-sparse | 5.29 | 5.89 | 5.29 | 1.00× | 1.11× | 12/24 | 19/24 |
| composite-one | 18.99 | 18.29 | 18.79 | 1.00× | 0.97× | 11/24 | 9/24 |
| composite-hot | 8.11 | 9.70 | 8.21 | 1.02× | 1.21× | 13/24 | 19/24 |
| composite-wide | 34.02 | 24.20 | 33.55 | 0.99× | 0.70× | 11/24 | 0/24 |
| distinct-one | 24.42 | 29.65 | 24.55 | 0.98× | 1.21× | 11/24 | 22/24 |
| distinct-wide | 10.76 | 18.84 | 11.34 | 0.90× | 1.75× | 11/24 | 23/24 |
| distinct-hot | 9.12 | 17.44 | 8.93 | 1.03× | 1.99× | 16/24 | 23/24 |
| distinct-sparse | 5.77 | 6.20 | 5.83 | 1.00× | 1.10× | 13/24 | 20/24 |
| self-many-exact | 27.73 | 36.35 | 28.06 | 1.01× | 1.28× | 13/24 | 24/24 |
| self-many-group | 50.14 | 42.30 | 48.08 | 0.99× | 0.91× | 11/24 | 4/24 |
| self-hot-group | 13.68 | 20.99 | 14.41 | 0.98× | 1.50× | 11/24 | 24/24 |
| self-spread-group | 12.05 | 18.63 | 12.26 | 0.98× | 1.51× | 7/24 | 24/24 |
| exact-URL-8 | 111.14 | 145.15 | 107.34 | 1.06× | 1.35× | 18/24 | 24/24 |
| exact-Title-8 | 128.20 | 177.10 | 126.43 | 0.98× | 1.41× | 11/24 | 22/24 |
| short-collisions-exact | 2.58 | 3.10 | 2.55 | 1.01× | 1.20× | 14/24 | 22/24 |
| degree-single | 18.68 | 19.66 | 18.24 | 1.00× | 1.04× | 12/24 | 14/24 |
| degree-common | 12.05 | 16.88 | 12.77 | 0.99× | 1.41× | 11/24 | 24/24 |

[offset48-a](offset48-a.csv) · [offset48-b](offset48-b.csv)

