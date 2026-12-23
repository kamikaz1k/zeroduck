### v46 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v46 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 31.00 | 11.29 | 2.71× | 20/20 |
| Hits regions | 9.31 | 4.60 | 2.01× | 20/20 |
| SF10 lineitem | 133.86 | 49.37 | 2.64× | 20/20 |
| Q2 count | 27.15 | 3.62 | 7.76× | 20/20 |
| Q8 grouped count | 27.90 | 3.09 | 8.99× | 20/20 |
| URL nonempty | 49.74 | 24.20 | 2.07× | 20/20 |
| Title nonempty | 87.08 | 51.66 | 1.64× | 20/20 |
| Model nonempty | 4.08 | 0.90 | 4.12× | 20/20 |
| Q37 URL ranking | 57.14 | 27.46 | 2.04× | 20/20 |
| Q38 Title ranking | 42.60 | 14.05 | 2.74× | 20/20 |
| Q5 distinct users | 312.70 | 114.62 | 2.75× | 20/20 |
| Q6 distinct phrases | 502.61 | 334.62 | 1.57× | 18/20 |
| Q13 phrase ranking | 457.44 | 299.94 | 1.49× | 14/20 |
| Q21 URL contains | 1495.42 | 470.30 | 3.16× | 20/20 |

The geometric mean against DuckDB was **2.77×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.30× (3,238.0 ms for DuckDB and 1,409.7 ms for the candidate).

[v46-direct-a](v46-direct-a.csv) · [v46-direct-b](v46-direct-b.csv)

