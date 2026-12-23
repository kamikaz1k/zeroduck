### v47 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 33.37 | 12.06 | 2.67× | 20/20 |
| Hits regions | 11.70 | 5.88 | 1.98× | 18/20 |
| SF10 lineitem | 129.72 | 47.88 | 2.78× | 20/20 |
| Q2 count | 28.22 | 3.79 | 7.80× | 20/20 |
| Q8 grouped count | 29.94 | 3.33 | 8.67× | 20/20 |
| URL nonempty | 56.48 | 11.26 | 5.14× | 20/20 |
| Title nonempty | 83.49 | 39.77 | 2.03× | 20/20 |
| Model nonempty | 4.67 | 1.11 | 4.09× | 20/20 |
| Q37 URL ranking | 54.35 | 26.36 | 2.09× | 20/20 |
| Q38 Title ranking | 40.34 | 13.99 | 2.65× | 20/20 |
| Q5 distinct users | 320.48 | 117.14 | 2.78× | 20/20 |
| Q6 distinct phrases | 440.15 | 278.69 | 1.65× | 19/20 |
| Q13 phrase ranking | 430.38 | 266.82 | 1.64× | 20/20 |
| Q21 URL contains | 1446.36 | 424.50 | 3.19× | 20/20 |

The geometric mean against DuckDB was **3.03×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.48× (3,109.7 ms for DuckDB and 1,252.6 ms for the candidate).

[v47-third-direct-a](v47-third-direct-a.csv) · [v47-third-direct-b](v47-third-direct-b.csv)

