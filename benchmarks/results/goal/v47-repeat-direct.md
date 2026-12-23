### v47 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 59.01 | 22.69 | 2.93× | 20/20 |
| Hits regions | 13.66 | 7.28 | 1.88× | 20/20 |
| SF10 lineitem | 159.66 | 66.53 | 2.53× | 20/20 |
| Q2 count | 73.61 | 9.47 | 7.54× | 20/20 |
| Q8 grouped count | 46.06 | 4.69 | 9.80× | 20/20 |
| URL nonempty | 76.24 | 13.63 | 5.83× | 20/20 |
| Title nonempty | 127.67 | 62.72 | 2.08× | 20/20 |
| Model nonempty | 4.90 | 1.32 | 3.89× | 20/20 |
| Q37 URL ranking | 73.11 | 35.61 | 1.99× | 17/20 |
| Q38 Title ranking | 39.28 | 15.04 | 2.55× | 20/20 |
| Q5 distinct users | 591.17 | 368.35 | 1.31× | 16/20 |
| Q6 distinct phrases | 962.13 | 1203.11 | 1.21× | 12/20 |
| Q13 phrase ranking | 755.97 | 604.50 | 1.67× | 15/20 |
| Q21 URL contains | 2342.52 | 750.74 | 3.47× | 18/20 |

The geometric mean against DuckDB was **2.84×**. The candidate won 14 of 14 paired medians and reached 2× on 9. The ratio of summed per-query medians was 1.68× (5,325.0 ms for DuckDB and 3,165.7 ms for the candidate).

[v47-repeat-direct-a](v47-repeat-direct-a.csv) · [v47-repeat-direct-b](v47-repeat-direct-b.csv)

