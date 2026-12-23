### direct-index-quiet versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.97 | 29.95 | 10.41 | 1.01× | 2.86× | 11/20 | 20/20 |
| Hits regions | 5.20 | 10.65 | 4.94 | 1.03× | 2.10× | 14/20 | 20/20 |
| SF10 lineitem | 44.77 | 119.69 | 45.26 | 0.99× | 2.69× | 8/20 | 20/20 |
| Q2 count | 3.65 | 26.99 | 3.51 | 1.04× | 7.76× | 12/20 | 20/20 |
| Q8 grouped count | 3.31 | 29.08 | 3.33 | 1.00× | 8.98× | 10/20 | 20/20 |
| URL nonempty | 10.24 | 50.69 | 10.67 | 0.99× | 4.66× | 7/20 | 20/20 |
| Title nonempty | 37.28 | 78.88 | 36.72 | 1.01× | 2.14× | 11/20 | 20/20 |
| Model nonempty | 1.01 | 4.54 | 1.01 | 1.01× | 4.40× | 11/20 | 20/20 |
| Q37 URL ranking | 25.45 | 57.70 | 25.64 | 1.00× | 2.14× | 9/20 | 20/20 |
| Q38 Title ranking | 12.38 | 33.92 | 12.50 | 1.00× | 2.66× | 9/20 | 20/20 |
| Q5 distinct users | 100.40 | 298.92 | 106.58 | 0.96× | 2.89× | 6/20 | 20/20 |
| Q6 distinct phrases | 239.16 | 404.00 | 242.62 | 1.00× | 1.66× | 9/20 | 19/20 |
| Q13 phrase ranking | 268.59 | 460.34 | 290.89 | 0.99× | 1.60× | 10/20 | 19/20 |
| Q21 URL contains | 373.36 | 1280.13 | 403.37 | 0.99× | 3.34× | 9/20 | 19/20 |
| report-Q9-100 | 241.09 | 470.35 | 223.19 | 1.10× | 2.18× | 15/20 | 19/20 |
| report-Q11-100 | 56.11 | 125.86 | 50.25 | 1.04× | 2.41× | 14/20 | 20/20 |
| report-Q14-100 | 494.93 | 949.33 | 432.54 | 1.09× | 2.50× | 13/20 | 20/20 |
| report-Q15-100 | 387.80 | 570.13 | 361.80 | 1.10× | 1.62× | 14/20 | 20/20 |

[quiet48-a](quiet48-a.csv)

