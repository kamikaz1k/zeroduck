### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 4.21 | 31.06 | 4.34 | 1.03× | 7.30× | 13/24 | 24/24 |
| Q8 grouped count | 3.64 | 32.17 | 3.57 | 1.01× | 9.23× | 13/24 | 24/24 |
| Q37 URL ranking | 30.41 | 63.22 | 30.78 | 0.97× | 2.06× | 7/24 | 23/24 |
| Q38 Title ranking | 13.94 | 35.79 | 14.49 | 0.97× | 2.52× | 8/24 | 24/24 |
| Q5 distinct users | 123.05 | 365.87 | 125.94 | 1.02× | 3.01× | 14/24 | 24/24 |
| Q6 distinct phrases | 353.57 | 527.95 | 289.95 | 1.14× | 1.61× | 15/24 | 22/24 |
| Q13 phrase ranking | 289.15 | 471.28 | 303.70 | 0.92× | 1.60× | 8/24 | 18/24 |
| Q21 URL contains | 408.69 | 1302.81 | 373.77 | 1.05× | 3.69× | 14/24 | 24/24 |
| report-Q9-100 | 217.83 | 425.38 | 225.79 | 0.94× | 1.75× | 9/24 | 23/24 |
| report-Q14-100 | 406.56 | 1022.78 | 416.54 | 1.02× | 2.29× | 13/24 | 24/24 |
| report-Q15-100 | 382.82 | 592.06 | 383.85 | 1.05× | 1.60× | 14/24 | 23/24 |
| URL nonempty | 10.59 | 50.09 | 10.56 | 1.01× | 4.82× | 15/24 | 24/24 |
| Title nonempty | 37.54 | 81.91 | 37.94 | 1.00× | 2.13× | 12/24 | 24/24 |
| NYC taxi | 14.07 | 38.42 | 15.25 | 1.03× | 2.69× | 13/24 | 24/24 |
| SF10 lineitem | 48.41 | 129.50 | 47.21 | 1.06× | 2.76× | 18/24 | 24/24 |

[read48-a](read48-a.csv) · [read48-b](read48-b.csv)

