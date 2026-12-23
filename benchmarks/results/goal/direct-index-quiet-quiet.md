### direct-index-quiet versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.75 | 29.99 | 10.80 | 1.01× | 2.85× | 21/40 | 40/40 |
| Hits regions | 5.76 | 11.19 | 5.42 | 1.02× | 2.05× | 25/40 | 39/40 |
| SF10 lineitem | 43.97 | 116.45 | 43.29 | 0.99× | 2.68× | 18/40 | 40/40 |
| Q2 count | 3.55 | 26.55 | 3.43 | 1.01× | 7.79× | 23/40 | 40/40 |
| Q8 grouped count | 3.18 | 28.40 | 3.20 | 1.01× | 9.26× | 22/40 | 40/40 |
| URL nonempty | 10.33 | 51.17 | 10.51 | 1.00× | 4.82× | 18/40 | 40/40 |
| Title nonempty | 37.79 | 86.93 | 37.78 | 1.00× | 2.14× | 20/40 | 40/40 |
| Model nonempty | 1.01 | 4.69 | 1.08 | 1.00× | 4.40× | 20/40 | 40/40 |
| Q37 URL ranking | 27.02 | 59.15 | 26.96 | 1.00× | 2.11× | 19/40 | 39/40 |
| Q38 Title ranking | 13.20 | 35.58 | 13.28 | 0.99× | 2.68× | 17/40 | 40/40 |
| Q5 distinct users | 106.42 | 322.16 | 110.99 | 0.99× | 2.92× | 18/40 | 40/40 |
| Q6 distinct phrases | 268.28 | 410.88 | 253.58 | 1.00× | 1.60× | 20/40 | 38/40 |
| Q13 phrase ranking | 264.90 | 441.55 | 280.95 | 0.98× | 1.52× | 16/40 | 38/40 |
| Q21 URL contains | 371.16 | 1290.59 | 380.03 | 0.99× | 3.43× | 18/40 | 39/40 |
| report-Q9-100 | 233.01 | 446.10 | 208.06 | 1.10× | 2.10× | 30/40 | 39/40 |
| report-Q11-100 | 52.32 | 124.65 | 49.84 | 1.03× | 2.42× | 29/40 | 40/40 |
| report-Q14-100 | 452.18 | 909.74 | 413.68 | 1.03× | 2.30× | 21/40 | 40/40 |
| report-Q15-100 | 378.25 | 570.92 | 368.49 | 1.04× | 1.62× | 26/40 | 40/40 |

[quiet48-a](quiet48-a.csv) · [quiet48-b](quiet48-b.csv)

