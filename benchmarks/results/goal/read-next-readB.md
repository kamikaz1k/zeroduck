### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| SF10 lineitem | 46.99 | 119.56 | 46.63 | 1.02× | 2.64× | 6/12 | 12/12 |
| NYC taxi | 13.74 | 37.94 | 12.69 | 1.06× | 2.79× | 7/12 | 12/12 |
| Title nonempty | 37.40 | 81.91 | 38.79 | 0.99× | 2.02× | 2/12 | 12/12 |
| URL nonempty | 10.67 | 50.93 | 10.63 | 1.01× | 4.71× | 10/12 | 12/12 |
| report-Q15-100 | 385.32 | 636.62 | 421.90 | 0.96× | 1.53× | 5/12 | 10/12 |
| report-Q14-100 | 397.62 | 1033.88 | 366.45 | 1.03× | 2.72× | 10/12 | 12/12 |
| report-Q9-100 | 215.74 | 409.38 | 216.00 | 1.01× | 1.90× | 7/12 | 11/12 |
| Q21 URL contains | 393.00 | 1281.48 | 376.74 | 1.05× | 3.21× | 7/12 | 12/12 |
| Q13 phrase ranking | 294.60 | 460.31 | 270.74 | 1.07× | 1.65× | 8/12 | 11/12 |
| Q6 distinct phrases | 312.15 | 483.28 | 310.20 | 1.22× | 1.60× | 7/12 | 12/12 |
| Q5 distinct users | 107.90 | 335.60 | 118.72 | 0.95× | 2.82× | 3/12 | 12/12 |
| Q38 Title ranking | 14.61 | 35.32 | 14.46 | 1.01× | 2.54× | 6/12 | 12/12 |
| Q37 URL ranking | 30.49 | 62.17 | 29.49 | 1.03× | 2.12× | 7/12 | 12/12 |
| Q8 grouped count | 3.37 | 29.74 | 3.29 | 1.00× | 9.70× | 6/12 | 12/12 |
| Q2 count | 3.60 | 30.38 | 3.85 | 0.94× | 7.87× | 4/12 | 12/12 |

[read48-b](read48-b.csv)

