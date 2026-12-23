### v47 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 48.39 | 20.75 | 2.42× | 16/16 |
| Hits regions | 11.32 | 6.40 | 2.04× | 16/16 |
| SF10 lineitem | 135.54 | 51.50 | 2.62× | 16/16 |
| Q2 count | 27.25 | 3.64 | 7.54× | 16/16 |
| Q8 grouped count | 30.74 | 3.42 | 8.89× | 16/16 |
| URL nonempty | 55.26 | 10.65 | 4.46× | 16/16 |
| Title nonempty | 90.42 | 44.19 | 2.17× | 16/16 |
| Model nonempty | 4.09 | 0.96 | 4.32× | 16/16 |
| Q37 URL ranking | 66.79 | 28.74 | 2.29× | 16/16 |
| Q38 Title ranking | 33.88 | 13.20 | 2.68× | 16/16 |
| Q5 distinct users | 344.35 | 131.93 | 2.69× | 16/16 |
| Q6 distinct phrases | 475.13 | 321.31 | 1.53× | 15/16 |
| Q13 phrase ranking | 518.86 | 326.93 | 1.51× | 15/16 |
| Q21 URL contains | 1521.31 | 482.61 | 3.35× | 14/16 |
| Q9 distinct users by region | 566.12 | 276.03 | 1.81× | 13/16 |
| Q11 distinct users by model | 124.44 | 53.88 | 2.29× | 16/16 |
| Q14 distinct users by phrase | 1099.25 | 424.55 | 2.22× | 16/16 |
| Q15 engine and phrase ranking | 617.60 | 391.13 | 1.55× | 16/16 |

The geometric mean against DuckDB was **2.72×**. The candidate won 18 of 18 paired medians and reached 2× on 14. The ratio of summed per-query medians was 2.23× (5,770.7 ms for DuckDB and 2,591.8 ms for the candidate).

[v47-third-expanded-a](v47-third-expanded-a.csv) · [v47-third-expanded-b](v47-third-expanded-b.csv)

