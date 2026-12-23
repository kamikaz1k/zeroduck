### v42 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v42 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 30.47 | 11.14 | 2.73× | 20/20 |
| Hits regions | 10.15 | 5.00 | 1.99× | 20/20 |
| SF10 lineitem | 109.08 | 42.79 | 2.59× | 20/20 |
| Q2 count | 27.26 | 3.84 | 7.43× | 20/20 |
| Q8 grouped count | 27.94 | 3.17 | 8.97× | 20/20 |
| URL nonempty | 50.45 | 10.86 | 4.72× | 20/20 |
| Title nonempty | 80.73 | 37.25 | 2.13× | 20/20 |
| Model nonempty | 4.08 | 0.93 | 4.26× | 20/20 |
| Q37 URL ranking | 52.63 | 25.29 | 2.11× | 20/20 |
| Q38 Title ranking | 34.95 | 12.89 | 2.68× | 20/20 |
| Q5 distinct users | 310.70 | 112.85 | 2.76× | 20/20 |
| Q6 distinct phrases | 369.59 | 282.47 | 1.24× | 15/20 |
| Q13 phrase ranking | 413.20 | 319.81 | 1.30× | 18/20 |
| Q21 URL contains | 1376.79 | 438.85 | 3.15× | 20/20 |

The geometric mean against DuckDB was **2.91×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.22× (2,898.0 ms for DuckDB and 1,307.1 ms for the candidate).

[v42-direct-a](v42-direct-a.csv) · [v42-direct-b](v42-direct-b.csv)

