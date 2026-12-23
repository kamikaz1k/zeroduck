### v45 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v45 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 35.56 | 12.96 | 2.79× | 20/20 |
| Hits regions | 11.14 | 5.35 | 2.05× | 20/20 |
| SF10 lineitem | 127.80 | 50.53 | 2.56× | 20/20 |
| Q2 count | 29.58 | 3.94 | 7.59× | 20/20 |
| Q8 grouped count | 47.46 | 5.11 | 9.16× | 20/20 |
| URL nonempty | 58.91 | 11.81 | 4.83× | 19/20 |
| Title nonempty | 105.67 | 52.72 | 2.19× | 20/20 |
| Model nonempty | 4.79 | 1.10 | 4.17× | 20/20 |
| Q37 URL ranking | 72.19 | 39.14 | 1.91× | 18/20 |
| Q38 Title ranking | 41.70 | 17.06 | 2.59× | 20/20 |
| Q5 distinct users | 567.15 | 171.38 | 2.98× | 20/20 |
| Q6 distinct phrases | 507.20 | 429.17 | 1.16× | 11/20 |
| Q13 phrase ranking | 757.38 | 536.04 | 1.26× | 12/20 |
| Q21 URL contains | 2005.04 | 839.95 | 2.74× | 20/20 |

The geometric mean against DuckDB was **2.88×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.01× (4,371.6 ms for DuckDB and 2,176.2 ms for the candidate).

[v45-busy-direct-a](v45-busy-direct-a.csv) · [v45-busy-direct-b](v45-busy-direct-b.csv)

