### key-pipeline versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-8 | 89.53 | 124.98 | 77.00 | 1.17× | 1.25× | 5/8 | 7/8 |
| report-Q15-8 | 86.08 | 76.61 | 75.45 | 1.15× | 1.04× | 6/8 | 5/8 |
| composite-one | 45.28 | 28.07 | 33.36 | 1.55× | 0.77× | 7/8 | 2/8 |
| composite-wide | 61.56 | 23.83 | 61.31 | 1.16× | 0.49× | 5/8 | 0/8 |
| composite-sparse | 8.42 | 7.96 | 8.72 | 0.96× | 0.94× | 2/8 | 2/8 |
| composite-hot | 8.38 | 10.37 | 7.48 | 0.95× | 1.26× | 3/8 | 6/8 |
| distinct-one | 32.44 | 34.76 | 37.02 | 1.05× | 1.10× | 4/8 | 6/8 |
| distinct-hot | 11.51 | 25.25 | 13.76 | 1.00× | 2.01× | 4/8 | 8/8 |
| self-dict-exact | 2.66 | 6.10 | 2.74 | 0.97× | 2.39× | 3/8 | 8/8 |
| self-dict-group | 4.68 | 7.84 | 4.51 | 1.00× | 1.59× | 4/8 | 8/8 |
| self-hot-group | 15.75 | 27.28 | 15.33 | 1.02× | 1.72× | 6/8 | 8/8 |
| self-many-exact | 51.11 | 44.09 | 52.95 | 0.99× | 0.95× | 3/8 | 4/8 |
| self-many-group | 53.47 | 51.30 | 62.36 | 0.95× | 0.84× | 2/8 | 2/8 |
| self-spread-group | 15.53 | 22.20 | 15.23 | 1.04× | 1.45× | 6/8 | 8/8 |
| exact-URL-8 | 159.13 | 193.89 | 179.49 | 0.90× | 1.05× | 2/8 | 4/8 |
| exact-Title-8 | 130.66 | 184.77 | 142.36 | 0.98× | 1.30× | 4/8 | 8/8 |
| exact-Referer-8 | 139.66 | 159.37 | 143.44 | 1.00× | 1.10× | 3/8 | 8/8 |
| phrases8 | 35.05 | 38.40 | 34.67 | 1.03× | 1.16× | 5/8 | 7/8 |
| top8 | 36.84 | 39.67 | 37.16 | 1.04× | 1.11× | 7/8 | 7/8 |
| report-Q11-100 | 90.53 | 137.33 | 91.66 | 0.99× | 1.47× | 4/8 | 7/8 |
| report-Q14-100 | 582.82 | 994.32 | 565.17 | 1.12× | 1.91× | 5/8 | 7/8 |
| report-Q15-100 | 571.94 | 649.79 | 498.87 | 1.18× | 1.29× | 7/8 | 8/8 |
| Q6 distinct phrases | 311.64 | 435.08 | 309.16 | 1.06× | 1.38× | 6/8 | 7/8 |
| Q13 phrase ranking | 339.24 | 470.69 | 305.26 | 1.18× | 1.62× | 6/8 | 8/8 |

[queue-keys](queue-keys.csv)

