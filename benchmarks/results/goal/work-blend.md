### sched-byte versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 12.55 | 28.46 | 10.55 | 1.24× | 2.77× | 8/8 | 8/8 |
| Hits regions | 5.62 | 9.04 | 4.43 | 1.24× | 2.02× | 7/8 | 8/8 |
| SF10 lineitem | 58.20 | 113.38 | 44.04 | 1.33× | 2.61× | 8/8 | 8/8 |
| Q2 count | 3.62 | 27.61 | 3.77 | 0.99× | 7.41× | 4/8 | 8/8 |
| Q8 grouped count | 2.77 | 26.25 | 2.89 | 0.96× | 9.06× | 2/8 | 8/8 |
| URL nonempty | 29.82 | 52.33 | 29.38 | 1.00× | 1.85× | 4/8 | 8/8 |
| Title nonempty | 64.02 | 78.92 | 45.86 | 1.40× | 1.64× | 8/8 | 8/8 |
| Model nonempty | 1.24 | 4.88 | 1.08 | 1.10× | 4.49× | 7/8 | 8/8 |
| Q37 URL ranking | 37.52 | 53.67 | 37.15 | 1.01× | 1.48× | 4/8 | 8/8 |
| Q38 Title ranking | 17.35 | 34.28 | 16.11 | 1.03× | 2.02× | 5/8 | 8/8 |
| Q5 distinct users | 107.97 | 286.99 | 101.84 | 1.04× | 2.82× | 6/8 | 8/8 |
| Q6 distinct phrases | 317.64 | 399.30 | 266.56 | 1.13× | 1.49× | 7/8 | 7/8 |
| Q13 phrase ranking | 361.22 | 492.51 | 371.44 | 0.99× | 1.32× | 4/8 | 6/8 |
| Q21 URL contains | 418.96 | 1141.35 | 429.72 | 0.96× | 2.55× | 2/8 | 7/8 |

The geometric mean against DuckDB was **2.57×** (2.30× for v37). The candidate won 14 of 14 paired medians and reached 2× on 9. The ratio of summed per-query medians was 2.01× (2,749.0 ms for DuckDB and 1,364.8 ms for the candidate).

[work-blend](work-blend.csv)

