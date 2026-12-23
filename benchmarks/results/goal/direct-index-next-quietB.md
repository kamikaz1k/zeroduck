### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 378.25 | 574.08 | 359.64 | 1.06× | 1.65× | 12/20 | 19/20 |
| report-Q14-100 | 380.76 | 866.72 | 363.77 | 1.02× | 2.22× | 11/20 | 20/20 |
| report-Q11-100 | 51.00 | 124.10 | 51.48 | 1.01× | 2.37× | 11/20 | 20/20 |
| report-Q9-100 | 225.09 | 421.02 | 198.71 | 1.14× | 2.10× | 17/20 | 20/20 |
| Q21 URL contains | 367.58 | 1300.82 | 391.38 | 1.01× | 3.39× | 11/20 | 20/20 |
| Q13 phrase ranking | 258.09 | 428.72 | 260.01 | 1.04× | 1.65× | 11/20 | 19/20 |
| Q6 distinct phrases | 293.13 | 416.83 | 265.41 | 1.02× | 1.63× | 11/20 | 17/20 |
| Q5 distinct users | 118.51 | 365.92 | 118.20 | 0.97× | 2.78× | 9/20 | 19/20 |
| Q38 Title ranking | 13.69 | 37.98 | 14.11 | 1.00× | 2.84× | 10/20 | 20/20 |
| Q37 URL ranking | 28.48 | 59.15 | 28.57 | 0.99× | 2.09× | 9/20 | 20/20 |
| Model nonempty | 1.11 | 4.91 | 1.10 | 0.99× | 4.38× | 9/20 | 20/20 |
| Title nonempty | 38.09 | 93.36 | 39.49 | 0.97× | 2.20× | 6/20 | 20/20 |
| URL nonempty | 10.47 | 51.95 | 10.29 | 1.01× | 4.90× | 12/20 | 20/20 |
| Q8 grouped count | 3.05 | 28.09 | 2.97 | 1.05× | 9.49× | 14/20 | 20/20 |
| Q2 count | 3.37 | 26.24 | 3.36 | 1.00× | 7.71× | 10/20 | 20/20 |
| SF10 lineitem | 42.79 | 116.01 | 42.95 | 1.00× | 2.65× | 10/20 | 20/20 |
| Hits regions | 5.97 | 11.92 | 6.04 | 1.00× | 2.00× | 10/20 | 19/20 |
| NYC taxi | 10.60 | 30.00 | 11.19 | 0.99× | 2.90× | 9/20 | 20/20 |

[quiet48-b](quiet48-b.csv)

