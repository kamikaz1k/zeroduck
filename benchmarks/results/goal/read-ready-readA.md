### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 4.82 | 31.59 | 4.56 | 1.03× | 6.82× | 6/12 | 12/12 |
| Q8 grouped count | 3.74 | 32.71 | 3.69 | 1.01× | 8.86× | 6/12 | 12/12 |
| Q37 URL ranking | 30.41 | 63.80 | 32.72 | 0.97× | 2.04× | 2/12 | 11/12 |
| Q38 Title ranking | 13.62 | 35.89 | 14.35 | 0.97× | 2.55× | 4/12 | 12/12 |
| Q5 distinct users | 131.72 | 381.41 | 133.43 | 0.99× | 3.05× | 5/12 | 12/12 |
| Q6 distinct phrases | 419.84 | 546.04 | 330.79 | 1.02× | 1.59× | 7/12 | 10/12 |
| Q13 phrase ranking | 276.29 | 495.11 | 300.44 | 0.98× | 1.56× | 4/12 | 9/12 |
| Q21 URL contains | 448.77 | 1632.64 | 369.88 | 1.24× | 3.97× | 9/12 | 12/12 |
| report-Q9-100 | 220.69 | 491.05 | 255.40 | 0.91× | 1.65× | 4/12 | 11/12 |
| report-Q14-100 | 417.87 | 999.63 | 431.57 | 0.93× | 2.18× | 5/12 | 12/12 |
| report-Q15-100 | 374.12 | 587.87 | 374.49 | 0.99× | 1.62× | 6/12 | 12/12 |
| URL nonempty | 10.49 | 49.55 | 10.47 | 1.01× | 4.74× | 7/12 | 12/12 |
| Title nonempty | 38.30 | 83.13 | 37.84 | 1.02× | 2.16× | 8/12 | 12/12 |
| NYC taxi | 14.19 | 42.37 | 13.03 | 1.13× | 2.89× | 7/12 | 12/12 |
| SF10 lineitem | 53.93 | 153.47 | 51.98 | 1.07× | 2.92× | 9/12 | 12/12 |

[read48-a](read48-a.csv)

