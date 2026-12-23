### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.97 | 29.95 | 10.41 | 1.01× | 2.88× | 12/20 | 20/20 |
| Hits regions | 5.20 | 10.65 | 4.92 | 1.06× | 2.13× | 13/20 | 20/20 |
| SF10 lineitem | 44.77 | 119.69 | 44.93 | 0.99× | 2.67× | 7/20 | 20/20 |
| Q2 count | 3.65 | 26.99 | 3.45 | 1.05× | 7.66× | 12/20 | 20/20 |
| Q8 grouped count | 3.31 | 29.08 | 3.30 | 0.99× | 8.89× | 8/20 | 20/20 |
| URL nonempty | 10.24 | 50.69 | 10.56 | 1.00× | 4.60× | 10/20 | 20/20 |
| Title nonempty | 37.28 | 78.88 | 37.29 | 1.01× | 2.12× | 11/20 | 20/20 |
| Model nonempty | 1.01 | 4.54 | 0.99 | 0.99× | 4.50× | 10/20 | 20/20 |
| Q37 URL ranking | 25.45 | 57.70 | 25.83 | 1.00× | 2.07× | 10/20 | 20/20 |
| Q38 Title ranking | 12.38 | 33.92 | 12.31 | 1.02× | 2.75× | 14/20 | 20/20 |
| Q5 distinct users | 100.40 | 298.92 | 105.06 | 0.95× | 2.88× | 6/20 | 20/20 |
| Q6 distinct phrases | 239.16 | 404.00 | 238.40 | 1.02× | 1.78× | 14/20 | 20/20 |
| Q13 phrase ranking | 268.59 | 460.34 | 291.94 | 0.97× | 1.59× | 8/20 | 18/20 |
| Q21 URL contains | 373.36 | 1280.13 | 388.59 | 0.98× | 3.32× | 9/20 | 20/20 |
| report-Q9-100 | 241.09 | 470.35 | 233.98 | 1.04× | 1.98× | 12/20 | 20/20 |
| report-Q11-100 | 56.11 | 125.86 | 53.02 | 1.02× | 2.33× | 15/20 | 20/20 |
| report-Q14-100 | 494.93 | 949.33 | 458.94 | 1.01× | 2.20× | 10/20 | 20/20 |
| report-Q15-100 | 387.80 | 570.13 | 367.39 | 1.03× | 1.59× | 12/20 | 20/20 |

[quiet48-a](quiet48-a.csv)

