### start-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.15 | 390.64 | 237.87 | 1.00× | 1.65× | 6/12 | 10/12 |
| Q13 phrase ranking | 278.08 | 442.73 | 288.14 | 0.97× | 1.48× | 5/12 | 12/12 |
| report-Q14-100 | 482.55 | 1177.22 | 470.58 | 0.89× | 2.19× | 4/12 | 12/12 |
| report-Q15-100 | 550.79 | 809.05 | 575.84 | 0.99× | 1.50× | 6/12 | 10/12 |
| phrases8 | 33.47 | 56.62 | 45.21 | 0.82× | 1.21× | 3/12 | 10/12 |
| top8 | 34.54 | 47.14 | 38.23 | 0.90× | 1.16× | 1/12 | 11/12 |
| Q37 URL ranking | 26.83 | 56.70 | 32.05 | 0.83× | 1.75× | 0/12 | 12/12 |
| Q38 Title ranking | 13.26 | 32.98 | 13.82 | 0.98× | 2.39× | 5/12 | 12/12 |
| exact-Title-8 | 123.99 | 178.08 | 124.24 | 0.95× | 1.39× | 5/12 | 11/12 |
| exact-URL-8 | 103.18 | 145.45 | 114.01 | 0.91× | 1.32× | 2/12 | 11/12 |
| exact-Referer-8 | 122.42 | 162.27 | 119.61 | 0.98× | 1.31× | 5/12 | 11/12 |
| short-be3-exact | 2.29 | 5.16 | 2.59 | 0.90× | 2.12× | 3/12 | 12/12 |
| self-many-exact | 35.08 | 41.83 | 29.12 | 1.09× | 1.40× | 10/12 | 10/12 |
| self-hot-group | 16.20 | 29.92 | 13.94 | 1.04× | 2.16× | 8/12 | 12/12 |
| self-many-group | 59.99 | 55.95 | 56.33 | 0.95× | 0.94× | 6/12 | 4/12 |
| self-spread-group | 13.99 | 21.86 | 13.71 | 1.01× | 1.49× | 8/12 | 12/12 |
| short-collisions-exact | 3.99 | 3.36 | 3.30 | 1.11× | 1.03× | 10/12 | 7/12 |
| large-4-exact | 69.51 | 53.88 | 70.95 | 0.96× | 0.75× | 5/12 | 2/12 |
| large-8-exact | 173.14 | 99.91 | 153.66 | 1.07× | 0.60× | 7/12 | 3/12 |
| large-17-group | 449.36 | 253.30 | 468.01 | 0.98× | 0.55× | 6/12 | 1/12 |
| large-27-exact | 828.08 | 382.30 | 738.19 | 1.06× | 0.52× | 8/12 | 0/12 |

[starts48-a](starts48-a.csv)

