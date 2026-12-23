### v45 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v45 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 50.17 | 19.30 | 2.53× | 16/16 |
| Hits regions | 15.95 | 7.47 | 2.00× | 16/16 |
| SF10 lineitem | 221.43 | 79.57 | 2.52× | 16/16 |
| Q2 count | 45.74 | 5.96 | 7.18× | 16/16 |
| Q8 grouped count | 57.16 | 5.96 | 8.86× | 16/16 |
| URL nonempty | 87.14 | 15.21 | 6.25× | 16/16 |
| Title nonempty | 93.30 | 41.66 | 2.24× | 16/16 |
| Model nonempty | 9.95 | 2.79 | 4.23× | 16/16 |
| Q37 URL ranking | 87.96 | 39.95 | 2.05× | 14/16 |
| Q38 Title ranking | 47.24 | 26.07 | 2.29× | 16/16 |
| Q5 distinct users | 434.54 | 191.95 | 2.53× | 14/16 |
| Q6 distinct phrases | 1482.14 | 1534.44 | 1.05× | 8/16 |
| Q13 phrase ranking | 773.57 | 568.57 | 1.39× | 12/16 |
| Q21 URL contains | 1989.29 | 574.18 | 3.01× | 16/16 |
| Q9 distinct users by region | 1384.18 | 871.84 | 1.42× | 12/16 |
| Q11 distinct users by model | 319.36 | 156.68 | 1.79× | 16/16 |
| Q14 distinct users by phrase | 2262.51 | 1143.45 | 1.78× | 14/16 |
| Q15 engine and phrase ranking | 1331.80 | 1022.13 | 1.10× | 10/16 |

The geometric mean against DuckDB was **2.48×**. The candidate won 18 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 1.70× (10,693.4 ms for DuckDB and 6,307.2 ms for the candidate).

[v45-busy-expanded-a](v45-busy-expanded-a.csv) · [v45-busy-expanded-b](v45-busy-expanded-b.csv)

