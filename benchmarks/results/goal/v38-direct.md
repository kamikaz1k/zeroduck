### v38 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v38 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 32.95 | 12.44 | 2.72× | 20/20 |
| Hits regions | 8.17 | 3.96 | 2.05× | 20/20 |
| SF10 lineitem | 118.86 | 45.09 | 2.68× | 20/20 |
| Q2 count | 28.66 | 3.91 | 7.42× | 20/20 |
| Q8 grouped count | 28.59 | 3.26 | 8.85× | 20/20 |
| URL nonempty | 49.96 | 28.81 | 1.71× | 20/20 |
| Title nonempty | 85.00 | 53.31 | 1.68× | 20/20 |
| Model nonempty | 4.36 | 1.19 | 4.02× | 20/20 |
| Q37 URL ranking | 54.35 | 35.06 | 1.51× | 20/20 |
| Q38 Title ranking | 36.23 | 18.38 | 1.96× | 19/20 |
| Q5 distinct users | 299.35 | 106.86 | 2.82× | 20/20 |
| Q6 distinct phrases | 392.35 | 296.70 | 1.38× | 17/20 |
| Q13 phrase ranking | 445.29 | 321.21 | 1.24× | 18/20 |
| Q21 URL contains | 1312.54 | 426.34 | 3.02× | 20/20 |

The geometric mean against DuckDB was **2.55×**. The candidate won 14 of 14 paired medians and reached 2× on 8. The ratio of summed per-query medians was 2.14× (2,896.6 ms for DuckDB and 1,356.5 ms for the candidate).

[v38-a](v38-a.csv) · [v38-b](v38-b.csv)

