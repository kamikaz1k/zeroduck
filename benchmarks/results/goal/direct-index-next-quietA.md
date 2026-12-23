### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.97 | 29.95 | 10.41 | 1.00× | 2.84× | 10/20 | 20/20 |
| Hits regions | 5.20 | 10.65 | 4.70 | 1.04× | 2.18× | 12/20 | 20/20 |
| SF10 lineitem | 44.77 | 119.69 | 46.08 | 0.99× | 2.68× | 10/20 | 20/20 |
| Q2 count | 3.65 | 26.99 | 3.59 | 1.06× | 7.69× | 13/20 | 20/20 |
| Q8 grouped count | 3.31 | 29.08 | 3.24 | 0.99× | 9.22× | 10/20 | 20/20 |
| URL nonempty | 10.24 | 50.69 | 10.32 | 1.00× | 4.68× | 8/20 | 20/20 |
| Title nonempty | 37.28 | 78.88 | 37.05 | 1.01× | 2.12× | 12/20 | 20/20 |
| Model nonempty | 1.01 | 4.54 | 1.01 | 0.99× | 4.29× | 8/20 | 20/20 |
| Q37 URL ranking | 25.45 | 57.70 | 25.15 | 1.01× | 2.14× | 11/20 | 20/20 |
| Q38 Title ranking | 12.38 | 33.92 | 12.63 | 0.99× | 2.66× | 9/20 | 20/20 |
| Q5 distinct users | 100.40 | 298.92 | 104.10 | 0.97× | 2.88× | 6/20 | 19/20 |
| Q6 distinct phrases | 239.16 | 404.00 | 236.30 | 1.06× | 1.73× | 13/20 | 19/20 |
| Q13 phrase ranking | 268.59 | 460.34 | 260.17 | 1.05× | 1.60× | 11/20 | 18/20 |
| Q21 URL contains | 373.36 | 1280.13 | 363.62 | 1.04× | 3.53× | 13/20 | 20/20 |
| report-Q9-100 | 241.09 | 470.35 | 210.53 | 1.11× | 2.22× | 17/20 | 20/20 |
| report-Q11-100 | 56.11 | 125.86 | 52.42 | 1.02× | 2.41× | 14/20 | 20/20 |
| report-Q14-100 | 494.93 | 949.33 | 380.86 | 1.17× | 2.38× | 16/20 | 20/20 |
| report-Q15-100 | 387.80 | 570.13 | 351.01 | 1.12× | 1.67× | 14/20 | 20/20 |

[quiet48-a](quiet48-a.csv)

