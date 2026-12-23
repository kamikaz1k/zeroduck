### control-copy versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.75 | 29.99 | 10.46 | 1.00× | 2.88× | 20/40 | 40/40 |
| Hits regions | 5.76 | 11.19 | 5.43 | 1.05× | 2.09× | 25/40 | 39/40 |
| SF10 lineitem | 43.97 | 116.45 | 43.39 | 1.00× | 2.67× | 19/40 | 40/40 |
| Q2 count | 3.55 | 26.55 | 3.41 | 1.00× | 7.69× | 21/40 | 40/40 |
| Q8 grouped count | 3.18 | 28.40 | 3.18 | 0.99× | 9.21× | 17/40 | 40/40 |
| URL nonempty | 10.33 | 51.17 | 10.39 | 1.00× | 4.78× | 20/40 | 40/40 |
| Title nonempty | 37.79 | 86.93 | 38.20 | 1.01× | 2.14× | 23/40 | 40/40 |
| Model nonempty | 1.01 | 4.69 | 1.05 | 0.99× | 4.43× | 19/40 | 40/40 |
| Q37 URL ranking | 27.02 | 59.15 | 26.74 | 0.99× | 2.07× | 19/40 | 40/40 |
| Q38 Title ranking | 13.20 | 35.58 | 13.23 | 1.02× | 2.75× | 25/40 | 40/40 |
| Q5 distinct users | 106.42 | 322.16 | 110.72 | 0.99× | 2.95× | 19/40 | 40/40 |
| Q6 distinct phrases | 268.28 | 410.88 | 243.90 | 1.05× | 1.69× | 27/40 | 40/40 |
| Q13 phrase ranking | 264.90 | 441.55 | 291.47 | 0.98× | 1.57× | 16/40 | 35/40 |
| Q21 URL contains | 371.16 | 1290.59 | 375.99 | 1.00× | 3.34× | 20/40 | 40/40 |
| report-Q9-100 | 233.01 | 446.10 | 224.13 | 1.03× | 1.95× | 25/40 | 39/40 |
| report-Q11-100 | 52.32 | 124.65 | 51.29 | 1.01× | 2.33× | 25/40 | 40/40 |
| report-Q14-100 | 452.18 | 909.74 | 424.38 | 1.03× | 2.16× | 20/40 | 40/40 |
| report-Q15-100 | 378.25 | 570.92 | 370.16 | 1.03× | 1.56× | 22/40 | 39/40 |

[quiet48-a](quiet48-a.csv) · [quiet48-b](quiet48-b.csv)

