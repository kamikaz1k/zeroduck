### v37 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 25.91 | 28.40 | 14.71 | 1.84× | 1.94× | 6/6 | 6/6 |
| Hits regions | 6.74 | 7.98 | 4.08 | 1.64× | 1.96× | 5/6 | 6/6 |
| SF10 lineitem | 106.48 | 109.25 | 58.63 | 1.83× | 1.87× | 6/6 | 6/6 |
| Q2 count | 38.42 | 34.92 | 5.18 | 7.94× | 7.43× | 6/6 | 6/6 |
| Q8 grouped count | 17.33 | 27.98 | 3.36 | 5.20× | 8.32× | 6/6 | 6/6 |
| URL nonempty | 45.96 | 50.68 | 26.65 | 1.70× | 1.90× | 6/6 | 6/6 |
| Title nonempty | 86.69 | 76.28 | 62.41 | 1.39× | 1.23× | 6/6 | 6/6 |
| Model nonempty | 3.69 | 5.08 | 1.22 | 2.99× | 4.23× | 6/6 | 6/6 |
| Q37 URL ranking | 89.94 | 58.11 | 36.69 | 2.70× | 1.73× | 6/6 | 6/6 |
| Q38 Title ranking | 45.75 | 32.93 | 16.17 | 2.81× | 2.04× | 6/6 | 6/6 |
| Q5 distinct users | 360.16 | 298.31 | 112.82 | 3.25× | 2.81× | 6/6 | 6/6 |
| Q6 distinct phrases | 520.86 | 448.25 | 375.05 | 1.37× | 1.09× | 6/6 | 4/6 |
| Q13 phrase ranking | 605.69 | 481.15 | 363.24 | 1.60× | 1.18× | 6/6 | 6/6 |
| Q21 URL contains | 1281.95 | 1358.87 | 466.52 | 2.53× | 2.64× | 5/6 | 5/6 |

The geometric mean against DuckDB was **2.34×** (0.99× for v32). The candidate won 14 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.95× (3,018.2 ms for DuckDB and 1,546.7 ms for the candidate).

[v37-panel](v37-panel.csv)

