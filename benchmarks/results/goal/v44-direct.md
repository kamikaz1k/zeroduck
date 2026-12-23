### v44 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v44 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 29.87 | 11.24 | 2.75× | 20/20 |
| Hits regions | 9.03 | 4.30 | 2.03× | 20/20 |
| SF10 lineitem | 135.37 | 47.92 | 2.59× | 20/20 |
| Q2 count | 27.86 | 3.67 | 7.85× | 20/20 |
| Q8 grouped count | 28.29 | 3.26 | 9.30× | 20/20 |
| URL nonempty | 51.69 | 10.57 | 4.42× | 20/20 |
| Title nonempty | 87.06 | 41.30 | 2.23× | 20/20 |
| Model nonempty | 4.97 | 1.23 | 4.27× | 20/20 |
| Q37 URL ranking | 55.18 | 26.35 | 2.02× | 20/20 |
| Q38 Title ranking | 37.44 | 14.64 | 2.49× | 20/20 |
| Q5 distinct users | 337.37 | 109.56 | 2.99× | 20/20 |
| Q6 distinct phrases | 436.18 | 344.79 | 1.26× | 17/20 |
| Q13 phrase ranking | 483.13 | 360.61 | 1.23× | 17/20 |
| Q21 URL contains | 1521.75 | 532.69 | 3.05× | 20/20 |

The geometric mean against DuckDB was **2.91×**. The candidate won 14 of 14 paired medians and reached 2× on 12. The ratio of summed per-query medians was 2.15× (3,245.2 ms for DuckDB and 1,512.1 ms for the candidate).

[v44-direct-a](v44-direct-a.csv) · [v44-direct-b](v44-direct-b.csv)

