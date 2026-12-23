### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| SF10 lineitem | 46.99 | 119.56 | 44.88 | 1.06× | 2.73× | 9/12 | 12/12 |
| NYC taxi | 13.74 | 37.94 | 16.84 | 0.96× | 2.34× | 6/12 | 12/12 |
| Title nonempty | 37.40 | 81.91 | 38.36 | 1.00× | 2.05× | 4/12 | 12/12 |
| URL nonempty | 10.67 | 50.93 | 10.57 | 1.01× | 4.85× | 8/12 | 12/12 |
| report-Q15-100 | 385.32 | 636.62 | 393.57 | 1.09× | 1.60× | 8/12 | 11/12 |
| report-Q14-100 | 397.62 | 1033.88 | 407.92 | 1.03× | 2.40× | 8/12 | 12/12 |
| report-Q9-100 | 215.74 | 409.38 | 217.73 | 0.96× | 1.78× | 5/12 | 12/12 |
| Q21 URL contains | 393.00 | 1281.48 | 418.75 | 0.95× | 2.93× | 5/12 | 12/12 |
| Q13 phrase ranking | 294.60 | 460.31 | 310.00 | 0.86× | 1.65× | 4/12 | 9/12 |
| Q6 distinct phrases | 312.15 | 483.28 | 272.46 | 1.25× | 1.64× | 8/12 | 12/12 |
| Q5 distinct users | 107.90 | 335.60 | 103.41 | 1.03× | 3.01× | 9/12 | 12/12 |
| Q38 Title ranking | 14.61 | 35.32 | 14.78 | 0.97× | 2.44× | 4/12 | 12/12 |
| Q37 URL ranking | 30.49 | 62.17 | 29.79 | 0.96× | 2.08× | 5/12 | 12/12 |
| Q8 grouped count | 3.37 | 29.74 | 3.53 | 1.01× | 9.73× | 7/12 | 12/12 |
| Q2 count | 3.60 | 30.38 | 3.81 | 1.03× | 7.55× | 7/12 | 12/12 |

[read48-b](read48-b.csv)

