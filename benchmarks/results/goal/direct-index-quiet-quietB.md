### direct-index-quiet versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 378.25 | 574.08 | 370.28 | 1.02× | 1.55× | 12/20 | 20/20 |
| report-Q14-100 | 380.76 | 866.72 | 382.55 | 0.97× | 2.24× | 8/20 | 20/20 |
| report-Q11-100 | 51.00 | 124.10 | 49.34 | 1.03× | 2.43× | 15/20 | 20/20 |
| report-Q9-100 | 225.09 | 421.02 | 205.55 | 1.10× | 2.09× | 15/20 | 20/20 |
| Q21 URL contains | 367.58 | 1300.82 | 373.63 | 0.98× | 3.51× | 9/20 | 20/20 |
| Q13 phrase ranking | 258.09 | 428.72 | 273.21 | 0.97× | 1.52× | 6/20 | 19/20 |
| Q6 distinct phrases | 293.13 | 416.83 | 258.90 | 1.07× | 1.54× | 11/20 | 19/20 |
| Q5 distinct users | 118.51 | 365.92 | 116.60 | 1.04× | 3.07× | 12/20 | 20/20 |
| Q38 Title ranking | 13.69 | 37.98 | 14.50 | 0.96× | 2.72× | 8/20 | 20/20 |
| Q37 URL ranking | 28.48 | 59.15 | 28.10 | 1.00× | 2.03× | 10/20 | 19/20 |
| Model nonempty | 1.11 | 4.91 | 1.12 | 0.99× | 4.38× | 9/20 | 20/20 |
| Title nonempty | 38.09 | 93.36 | 38.92 | 0.99× | 2.18× | 9/20 | 20/20 |
| URL nonempty | 10.47 | 51.95 | 10.48 | 1.00× | 4.88× | 11/20 | 20/20 |
| Q8 grouped count | 3.05 | 28.09 | 3.08 | 1.01× | 9.42× | 12/20 | 20/20 |
| Q2 count | 3.37 | 26.24 | 3.32 | 1.01× | 7.82× | 11/20 | 20/20 |
| SF10 lineitem | 42.79 | 116.01 | 42.42 | 1.00× | 2.68× | 10/20 | 20/20 |
| Hits regions | 5.97 | 11.92 | 5.95 | 1.02× | 2.03× | 11/20 | 19/20 |
| NYC taxi | 10.60 | 30.00 | 11.01 | 1.00× | 2.84× | 10/20 | 20/20 |

[quiet48-b](quiet48-b.csv)

