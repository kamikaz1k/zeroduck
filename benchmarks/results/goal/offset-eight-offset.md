### offset-eight versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 430.47 | 970.52 | 469.11 | 0.89× | 1.92× | 8/24 | 22/24 |
| report-Q15-100 | 363.12 | 616.05 | 365.24 | 0.98× | 1.59× | 11/24 | 24/24 |
| Q6 distinct phrases | 243.94 | 380.44 | 243.43 | 1.00× | 1.56× | 12/24 | 20/24 |
| Q13 phrase ranking | 267.37 | 445.77 | 280.13 | 1.01× | 1.68× | 13/24 | 22/24 |
| report-Q11-100 | 54.46 | 126.41 | 54.42 | 1.00× | 2.30× | 12/24 | 23/24 |
| report-Q14-8 | 46.12 | 79.16 | 45.77 | 1.00× | 1.68× | 12/24 | 24/24 |
| report-Q15-8 | 51.12 | 62.62 | 49.89 | 1.01× | 1.24× | 14/24 | 20/24 |
| mix-high | 16.64 | 11.42 | 16.87 | 0.97× | 0.64× | 8/24 | 0/24 |
| mix-dense | 10.99 | 5.68 | 10.86 | 1.00× | 0.52× | 13/24 | 0/24 |
| mix-low | 15.08 | 10.78 | 15.05 | 1.01× | 0.69× | 13/24 | 0/24 |
| mix-long | 19.55 | 19.04 | 17.81 | 1.03× | 0.99× | 14/24 | 11/24 |
| mix-many | 16.79 | 11.05 | 17.27 | 1.00× | 0.65× | 12/24 | 0/24 |
| mix-both | 15.06 | 9.75 | 15.24 | 1.00× | 0.63× | 11/24 | 0/24 |
| composite-sparse | 5.29 | 5.89 | 4.93 | 1.03× | 1.15× | 17/24 | 20/24 |
| composite-one | 18.99 | 18.29 | 18.85 | 1.04× | 0.99× | 13/24 | 11/24 |
| composite-hot | 8.11 | 9.70 | 8.07 | 0.98× | 1.16× | 12/24 | 21/24 |
| composite-wide | 34.02 | 24.20 | 33.95 | 0.93× | 0.70× | 11/24 | 0/24 |
| distinct-one | 24.42 | 29.65 | 24.26 | 1.01× | 1.25× | 16/24 | 23/24 |
| distinct-wide | 10.76 | 18.84 | 12.45 | 0.84× | 1.74× | 7/24 | 23/24 |
| distinct-hot | 9.12 | 17.44 | 9.00 | 1.02× | 1.99× | 17/24 | 24/24 |
| distinct-sparse | 5.77 | 6.20 | 5.73 | 0.99× | 1.07× | 10/24 | 19/24 |
| self-many-exact | 27.73 | 36.35 | 28.09 | 1.00× | 1.27× | 10/24 | 23/24 |
| self-many-group | 50.14 | 42.30 | 50.61 | 1.00× | 0.89× | 12/24 | 3/24 |
| self-hot-group | 13.68 | 20.99 | 13.75 | 0.99× | 1.53× | 10/24 | 24/24 |
| self-spread-group | 12.05 | 18.63 | 12.31 | 0.99× | 1.53× | 6/24 | 24/24 |
| exact-URL-8 | 111.14 | 145.15 | 116.01 | 0.99× | 1.28× | 11/24 | 23/24 |
| exact-Title-8 | 128.20 | 177.10 | 123.13 | 0.97× | 1.41× | 10/24 | 22/24 |
| short-collisions-exact | 2.58 | 3.10 | 2.57 | 1.04× | 1.18× | 17/24 | 20/24 |
| degree-single | 18.68 | 19.66 | 18.94 | 0.97× | 1.02× | 10/24 | 12/24 |
| degree-common | 12.05 | 16.88 | 12.12 | 1.06× | 1.46× | 14/24 | 23/24 |

[offset48-a](offset48-a.csv) · [offset48-b](offset48-b.csv)

