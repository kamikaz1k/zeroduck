### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 589.36 | 1408.78 | 623.61 | 1.13× | 2.31× | 16/24 | 23/24 |
| report-Q15-100 | 433.84 | 714.33 | 447.46 | 1.00× | 1.61× | 12/24 | 22/24 |
| Q6 distinct phrases | 309.26 | 497.76 | 334.79 | 0.94× | 1.60× | 11/24 | 21/24 |
| Q13 phrase ranking | 323.73 | 530.69 | 371.70 | 0.98× | 1.44× | 12/24 | 20/24 |
| report-Q11-100 | 58.56 | 148.98 | 68.16 | 0.92× | 2.28× | 10/24 | 23/24 |
| report-Q14-8 | 49.88 | 89.06 | 46.21 | 1.06× | 1.87× | 16/24 | 24/24 |
| report-Q15-8 | 52.08 | 66.63 | 50.36 | 1.04× | 1.25× | 14/24 | 21/24 |
| mix-high | 17.97 | 13.22 | 17.06 | 1.01× | 0.71× | 14/24 | 4/24 |
| mix-dense | 12.62 | 6.86 | 13.80 | 0.93× | 0.50× | 10/24 | 0/24 |
| mix-low | 19.19 | 12.44 | 18.63 | 1.02× | 0.67× | 14/24 | 0/24 |
| mix-long | 19.50 | 20.21 | 19.18 | 1.01× | 0.99× | 12/24 | 11/24 |
| mix-many | 19.13 | 13.37 | 18.44 | 1.00× | 0.65× | 11/24 | 1/24 |
| mix-both | 17.52 | 11.43 | 17.08 | 1.03× | 0.65× | 14/24 | 1/24 |
| composite-sparse | 6.28 | 7.02 | 6.49 | 0.90× | 1.03× | 11/24 | 13/24 |
| composite-one | 21.11 | 20.88 | 22.45 | 0.97× | 0.95× | 11/24 | 8/24 |
| composite-hot | 6.86 | 8.11 | 6.65 | 0.99× | 1.19× | 11/24 | 22/24 |
| composite-wide | 31.73 | 20.67 | 28.39 | 1.16× | 0.75× | 16/24 | 1/24 |
| distinct-one | 24.10 | 30.45 | 24.18 | 1.00× | 1.28× | 13/24 | 24/24 |
| distinct-wide | 10.95 | 21.56 | 11.37 | 1.08× | 2.02× | 14/24 | 24/24 |
| distinct-hot | 9.96 | 19.19 | 9.75 | 0.99× | 1.94× | 10/24 | 23/24 |
| distinct-sparse | 6.39 | 6.88 | 6.42 | 0.94× | 1.08× | 9/24 | 17/24 |
| self-many-exact | 36.22 | 48.68 | 41.00 | 0.96× | 1.18× | 11/24 | 22/24 |
| self-many-group | 55.41 | 48.10 | 53.41 | 1.06× | 0.94× | 13/24 | 10/24 |
| self-hot-group | 14.62 | 20.98 | 15.01 | 0.96× | 1.40× | 9/24 | 24/24 |
| self-spread-group | 15.05 | 20.67 | 15.03 | 1.00× | 1.41× | 12/24 | 24/24 |
| exact-URL-8 | 120.87 | 155.55 | 116.10 | 1.03× | 1.34× | 15/24 | 23/24 |
| exact-Title-8 | 146.20 | 227.12 | 139.61 | 1.06× | 1.43× | 13/24 | 22/24 |
| short-collisions-exact | 3.67 | 3.58 | 3.66 | 1.02× | 0.96× | 13/24 | 7/24 |

[stream48-a](stream48-a.csv) · [stream48-b](stream48-b.csv)

