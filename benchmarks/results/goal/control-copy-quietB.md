### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 378.25 | 574.08 | 381.34 | 0.97× | 1.52× | 10/20 | 19/20 |
| report-Q14-100 | 380.76 | 866.72 | 388.69 | 1.03× | 2.16× | 10/20 | 20/20 |
| report-Q11-100 | 51.00 | 124.10 | 50.68 | 1.00× | 2.33× | 10/20 | 20/20 |
| report-Q9-100 | 225.09 | 421.02 | 220.38 | 1.02× | 1.91× | 13/20 | 19/20 |
| Q21 URL contains | 367.58 | 1300.82 | 362.03 | 1.01× | 3.34× | 11/20 | 20/20 |
| Q13 phrase ranking | 258.09 | 428.72 | 291.47 | 0.99× | 1.54× | 8/20 | 17/20 |
| Q6 distinct phrases | 293.13 | 416.83 | 250.42 | 1.17× | 1.58× | 13/20 | 20/20 |
| Q5 distinct users | 118.51 | 365.92 | 116.72 | 1.05× | 2.99× | 13/20 | 20/20 |
| Q38 Title ranking | 13.69 | 37.98 | 14.53 | 1.00× | 2.73× | 11/20 | 20/20 |
| Q37 URL ranking | 28.48 | 59.15 | 28.13 | 0.98× | 2.08× | 9/20 | 20/20 |
| Model nonempty | 1.11 | 4.91 | 1.13 | 0.99× | 4.39× | 9/20 | 20/20 |
| Title nonempty | 38.09 | 93.36 | 38.40 | 1.01× | 2.28× | 12/20 | 20/20 |
| URL nonempty | 10.47 | 51.95 | 10.37 | 1.00× | 4.84× | 10/20 | 20/20 |
| Q8 grouped count | 3.05 | 28.09 | 3.08 | 0.99× | 9.42× | 9/20 | 20/20 |
| Q2 count | 3.37 | 26.24 | 3.35 | 0.99× | 7.70× | 9/20 | 20/20 |
| SF10 lineitem | 42.79 | 116.01 | 41.92 | 1.00× | 2.67× | 12/20 | 20/20 |
| Hits regions | 5.97 | 11.92 | 6.04 | 1.04× | 2.04× | 12/20 | 19/20 |
| NYC taxi | 10.60 | 30.00 | 10.67 | 0.99× | 2.89× | 8/20 | 20/20 |

[quiet48-b](quiet48-b.csv)

