### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.75 | 29.99 | 10.75 | 1.00× | 2.87× | 19/40 | 40/40 |
| Hits regions | 5.76 | 11.19 | 5.45 | 1.02× | 2.09× | 22/40 | 39/40 |
| SF10 lineitem | 43.97 | 116.45 | 45.23 | 1.00× | 2.66× | 20/40 | 40/40 |
| Q2 count | 3.55 | 26.55 | 3.49 | 1.02× | 7.71× | 23/40 | 40/40 |
| Q8 grouped count | 3.18 | 28.40 | 3.05 | 1.02× | 9.40× | 24/40 | 40/40 |
| URL nonempty | 10.33 | 51.17 | 10.29 | 1.00× | 4.82× | 20/40 | 40/40 |
| Title nonempty | 37.79 | 86.93 | 37.90 | 1.00× | 2.14× | 18/40 | 40/40 |
| Model nonempty | 1.01 | 4.69 | 1.06 | 0.99× | 4.34× | 17/40 | 40/40 |
| Q37 URL ranking | 27.02 | 59.15 | 27.21 | 1.00× | 2.11× | 20/40 | 40/40 |
| Q38 Title ranking | 13.20 | 35.58 | 12.97 | 0.99× | 2.75× | 19/40 | 40/40 |
| Q5 distinct users | 106.42 | 322.16 | 110.18 | 0.97× | 2.83× | 15/40 | 38/40 |
| Q6 distinct phrases | 268.28 | 410.88 | 250.70 | 1.05× | 1.66× | 24/40 | 36/40 |
| Q13 phrase ranking | 264.90 | 441.55 | 260.15 | 1.05× | 1.62× | 22/40 | 37/40 |
| Q21 URL contains | 371.16 | 1290.59 | 380.53 | 1.03× | 3.41× | 24/40 | 40/40 |
| report-Q9-100 | 233.01 | 446.10 | 202.87 | 1.13× | 2.15× | 34/40 | 40/40 |
| report-Q11-100 | 52.32 | 124.65 | 51.91 | 1.02× | 2.39× | 25/40 | 40/40 |
| report-Q14-100 | 452.18 | 909.74 | 371.33 | 1.08× | 2.33× | 27/40 | 40/40 |
| report-Q15-100 | 378.25 | 570.92 | 355.49 | 1.08× | 1.65× | 26/40 | 39/40 |

[quiet48-a](quiet48-a.csv) · [quiet48-b](quiet48-b.csv)

