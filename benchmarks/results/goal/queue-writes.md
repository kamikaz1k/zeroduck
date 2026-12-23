### key-hint-store versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-8 | 89.53 | 124.98 | 78.23 | 1.14× | 1.34× | 5/8 | 6/8 |
| report-Q15-8 | 86.08 | 76.61 | 75.37 | 1.18× | 1.01× | 6/8 | 4/8 |
| composite-one | 45.28 | 28.07 | 29.33 | 1.51× | 0.90× | 6/8 | 2/8 |
| composite-wide | 61.56 | 23.83 | 75.60 | 1.15× | 0.54× | 6/8 | 0/8 |
| composite-sparse | 8.42 | 7.96 | 12.68 | 0.70× | 0.78× | 2/8 | 4/8 |
| composite-hot | 8.38 | 10.37 | 8.82 | 0.87× | 1.16× | 2/8 | 7/8 |
| distinct-one | 32.44 | 34.76 | 31.24 | 1.14× | 1.13× | 7/8 | 6/8 |
| distinct-hot | 11.51 | 25.25 | 12.41 | 0.97× | 2.10× | 2/8 | 8/8 |
| self-dict-exact | 2.66 | 6.10 | 2.63 | 1.02× | 2.40× | 5/8 | 8/8 |
| self-dict-group | 4.68 | 7.84 | 4.93 | 0.92× | 1.51× | 3/8 | 7/8 |
| self-hot-group | 15.75 | 27.28 | 25.85 | 0.60× | 1.02× | 0/8 | 4/8 |
| self-many-exact | 51.11 | 44.09 | 60.76 | 1.05× | 1.03× | 5/8 | 6/8 |
| self-many-group | 53.47 | 51.30 | 51.02 | 1.00× | 0.94× | 4/8 | 2/8 |
| self-spread-group | 15.53 | 22.20 | 18.51 | 0.85× | 1.20× | 1/8 | 8/8 |
| exact-URL-8 | 159.13 | 193.89 | 169.70 | 1.01× | 1.08× | 4/8 | 4/8 |
| exact-Title-8 | 130.66 | 184.77 | 138.48 | 0.98× | 1.28× | 3/8 | 8/8 |
| exact-Referer-8 | 139.66 | 159.37 | 156.39 | 0.96× | 1.11× | 3/8 | 5/8 |
| phrases8 | 35.05 | 38.40 | 31.68 | 1.09× | 1.22× | 7/8 | 8/8 |
| top8 | 36.84 | 39.67 | 35.04 | 1.06× | 1.13× | 7/8 | 8/8 |
| report-Q11-100 | 90.53 | 137.33 | 90.50 | 1.00× | 1.44× | 5/8 | 8/8 |
| report-Q14-100 | 582.82 | 994.32 | 577.11 | 1.09× | 1.76× | 6/8 | 8/8 |
| report-Q15-100 | 571.94 | 649.79 | 495.52 | 1.12× | 1.20× | 6/8 | 6/8 |
| Q6 distinct phrases | 311.64 | 435.08 | 329.81 | 1.02× | 1.30× | 4/8 | 6/8 |
| Q13 phrase ranking | 339.24 | 470.69 | 319.90 | 1.07× | 1.58× | 5/8 | 7/8 |

[queue-keys](queue-keys.csv)

