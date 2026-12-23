### v47 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 33.80 | 12.67 | 2.64× | 16/16 |
| Hits regions | 9.31 | 4.73 | 1.95× | 16/16 |
| SF10 lineitem | 126.39 | 49.34 | 2.58× | 16/16 |
| Q2 count | 31.82 | 4.92 | 6.61× | 16/16 |
| Q8 grouped count | 32.51 | 3.77 | 8.17× | 16/16 |
| URL nonempty | 57.92 | 11.42 | 5.01× | 16/16 |
| Title nonempty | 92.65 | 41.88 | 2.19× | 15/16 |
| Model nonempty | 4.90 | 1.08 | 4.62× | 16/16 |
| Q37 URL ranking | 58.64 | 29.15 | 2.01× | 16/16 |
| Q38 Title ranking | 38.01 | 14.36 | 2.64× | 16/16 |
| Q5 distinct users | 515.75 | 165.61 | 3.29× | 16/16 |
| Q6 distinct phrases | 549.09 | 397.73 | 1.46× | 14/16 |
| Q13 phrase ranking | 732.81 | 682.47 | 1.34× | 10/16 |
| Q21 URL contains | 3509.16 | 812.10 | 4.53× | 16/16 |
| Q9 distinct users by region | 614.23 | 548.08 | 1.57× | 11/16 |
| Q11 distinct users by model | 155.75 | 64.81 | 2.44× | 16/16 |
| Q14 distinct users by phrase | 1257.83 | 706.04 | 1.97× | 15/16 |
| Q15 engine and phrase ranking | 737.92 | 655.04 | 1.16× | 12/16 |

The geometric mean against DuckDB was **2.67×**. The candidate won 18 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 2.04× (8,558.5 ms for DuckDB and 4,205.2 ms for the candidate).

[v47-repeat-expanded-a](v47-repeat-expanded-a.csv) · [v47-repeat-expanded-b](v47-repeat-expanded-b.csv)

