### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 4.82 | 31.59 | 4.58 | 1.06× | 7.06× | 6/12 | 12/12 |
| Q8 grouped count | 3.74 | 32.71 | 3.59 | 1.01× | 8.97× | 6/12 | 12/12 |
| Q37 URL ranking | 30.41 | 63.80 | 34.38 | 1.02× | 2.07× | 6/12 | 12/12 |
| Q38 Title ranking | 13.62 | 35.89 | 13.54 | 1.02× | 2.65× | 7/12 | 12/12 |
| Q5 distinct users | 131.72 | 381.41 | 127.20 | 1.00× | 2.51× | 6/12 | 12/12 |
| Q6 distinct phrases | 419.84 | 546.04 | 321.30 | 1.21× | 1.70× | 9/12 | 12/12 |
| Q13 phrase ranking | 276.29 | 495.11 | 286.23 | 1.03× | 1.75× | 7/12 | 10/12 |
| Q21 URL contains | 448.77 | 1632.64 | 434.45 | 1.02× | 3.43× | 7/12 | 12/12 |
| report-Q9-100 | 220.69 | 491.05 | 212.74 | 1.00× | 1.92× | 6/12 | 12/12 |
| report-Q14-100 | 417.87 | 999.63 | 444.22 | 0.93× | 2.38× | 5/12 | 11/12 |
| report-Q15-100 | 374.12 | 587.87 | 375.36 | 1.06× | 1.47× | 8/12 | 11/12 |
| URL nonempty | 10.49 | 49.55 | 10.47 | 1.00× | 4.57× | 6/12 | 12/12 |
| Title nonempty | 38.30 | 83.13 | 37.48 | 0.99× | 2.17× | 5/12 | 12/12 |
| NYC taxi | 14.19 | 42.37 | 14.78 | 1.08× | 2.94× | 7/12 | 11/12 |
| SF10 lineitem | 53.93 | 153.47 | 58.69 | 0.96× | 2.81× | 5/12 | 12/12 |

[read48-a](read48-a.csv)

