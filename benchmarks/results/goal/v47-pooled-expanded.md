Pooled 3 complete v47 campaigns for Expanded 18. [All runs and host load](v47-pooled.md)

### v47 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 36.69 | 13.91 | 2.60× | 48/48 |
| Hits regions | 9.99 | 5.25 | 1.99× | 48/48 |
| SF10 lineitem | 130.83 | 51.18 | 2.62× | 48/48 |
| Q2 count | 28.49 | 3.81 | 7.38× | 48/48 |
| Q8 grouped count | 31.56 | 3.44 | 8.97× | 48/48 |
| URL nonempty | 59.48 | 11.44 | 4.78× | 48/48 |
| Title nonempty | 92.65 | 44.04 | 2.19× | 47/48 |
| Model nonempty | 4.27 | 1.00 | 4.38× | 48/48 |
| Q37 URL ranking | 59.64 | 29.65 | 2.04× | 48/48 |
| Q38 Title ranking | 37.51 | 13.86 | 2.65× | 48/48 |
| Q5 distinct users | 356.30 | 140.66 | 2.78× | 48/48 |
| Q6 distinct phrases | 521.35 | 338.23 | 1.48× | 44/48 |
| Q13 phrase ranking | 527.67 | 392.72 | 1.46× | 36/48 |
| Q21 URL contains | 1850.72 | 546.31 | 3.51× | 45/48 |
| Q9 distinct users by region | 598.80 | 335.56 | 1.73× | 40/48 |
| Q11 distinct users by model | 137.81 | 59.30 | 2.33× | 47/48 |
| Q14 distinct users by phrase | 1210.99 | 528.88 | 2.22× | 47/48 |
| Q15 engine and phrase ranking | 709.58 | 485.68 | 1.41× | 43/48 |

The geometric mean against DuckDB was **2.70×**. The candidate won 18 of 18 paired medians and reached 2× on 13. The ratio of summed per-query medians was 2.13× (6,404.3 ms for DuckDB and 3,004.9 ms for the candidate).

[v47-expanded-a](v47-expanded-a.csv) · [v47-expanded-b](v47-expanded-b.csv) · [v47-repeat-expanded-a](v47-repeat-expanded-a.csv) · [v47-repeat-expanded-b](v47-repeat-expanded-b.csv) · [v47-third-expanded-a](v47-third-expanded-a.csv) · [v47-third-expanded-b](v47-third-expanded-b.csv)

