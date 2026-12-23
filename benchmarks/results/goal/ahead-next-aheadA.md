### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 270.44 | 468.60 | 249.39 | 1.00× | 1.69× | 6/12 | 10/12 |
| Q13 phrase ranking | 346.89 | 611.26 | 334.32 | 0.98× | 1.50× | 6/12 | 9/12 |
| report-Q14-100 | 461.82 | 1027.35 | 399.07 | 1.03× | 2.36× | 7/12 | 12/12 |
| report-Q15-100 | 455.29 | 784.94 | 422.49 | 1.03× | 1.74× | 7/12 | 10/12 |
| phrases8 | 29.13 | 38.47 | 29.02 | 1.01× | 1.26× | 6/12 | 10/12 |
| top8 | 32.99 | 42.13 | 35.04 | 0.97× | 1.17× | 2/12 | 10/12 |
| Q37 URL ranking | 27.19 | 56.13 | 26.11 | 1.04× | 2.15× | 9/12 | 12/12 |
| Q38 Title ranking | 13.50 | 37.12 | 13.03 | 1.03× | 2.65× | 9/12 | 12/12 |
| exact-Title-8 | 141.93 | 190.13 | 126.76 | 1.08× | 1.41× | 7/12 | 12/12 |
| exact-URL-8 | 145.02 | 189.97 | 121.99 | 1.00× | 1.27× | 6/12 | 10/12 |
| exact-Referer-8 | 111.18 | 185.65 | 111.08 | 1.01× | 1.45× | 7/12 | 11/12 |
| short-be3-exact | 4.21 | 6.20 | 5.12 | 0.89× | 1.83× | 6/12 | 10/12 |
| self-many-exact | 34.77 | 41.86 | 31.13 | 1.04× | 1.22× | 7/12 | 10/12 |
| self-hot-group | 15.87 | 24.63 | 15.85 | 0.99× | 1.57× | 4/12 | 12/12 |
| self-many-group | 57.67 | 53.80 | 70.35 | 0.89× | 0.90× | 3/12 | 4/12 |
| self-spread-group | 12.88 | 20.96 | 13.48 | 0.94× | 1.51× | 3/12 | 12/12 |
| short-collisions-exact | 3.68 | 3.56 | 3.34 | 1.08× | 1.16× | 9/12 | 9/12 |
| large-4-exact | 65.03 | 59.96 | 76.73 | 0.98× | 0.75× | 5/12 | 2/12 |
| large-8-exact | 133.74 | 83.53 | 135.46 | 1.08× | 0.69× | 8/12 | 0/12 |
| large-17-group | 405.52 | 233.78 | 377.11 | 1.03× | 0.61× | 6/12 | 2/12 |
| large-27-exact | 785.90 | 306.10 | 738.37 | 1.11× | 0.42× | 9/12 | 0/12 |

[ahead48-a](ahead48-a.csv)

