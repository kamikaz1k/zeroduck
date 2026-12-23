### v47 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 36.50 | 13.48 | 2.77× | 16/16 |
| Hits regions | 10.10 | 4.82 | 2.02× | 16/16 |
| SF10 lineitem | 136.12 | 58.77 | 2.67× | 16/16 |
| Q2 count | 28.10 | 3.76 | 7.38× | 16/16 |
| Q8 grouped count | 30.84 | 3.33 | 9.26× | 16/16 |
| URL nonempty | 63.05 | 13.11 | 5.07× | 16/16 |
| Title nonempty | 99.55 | 46.23 | 2.31× | 16/16 |
| Model nonempty | 4.11 | 0.94 | 4.38× | 16/16 |
| Q37 URL ranking | 56.92 | 29.93 | 1.90× | 16/16 |
| Q38 Title ranking | 38.56 | 14.20 | 2.70× | 16/16 |
| Q5 distinct users | 309.12 | 114.22 | 2.77× | 16/16 |
| Q6 distinct phrases | 504.86 | 294.26 | 1.62× | 15/16 |
| Q13 phrase ranking | 435.99 | 336.15 | 1.49× | 11/16 |
| Q21 URL contains | 1573.56 | 445.88 | 3.53× | 15/16 |
| Q9 distinct users by region | 512.40 | 270.32 | 1.86× | 16/16 |
| Q11 distinct users by model | 141.19 | 58.06 | 2.18× | 15/16 |
| Q14 distinct users by phrase | 1135.57 | 515.66 | 2.29× | 16/16 |
| Q15 engine and phrase ranking | 699.61 | 445.97 | 1.40× | 15/16 |

The geometric mean against DuckDB was **2.75×**. The candidate won 18 of 18 paired medians and reached 2× on 13. The ratio of summed per-query medians was 2.18× (5,816.1 ms for DuckDB and 2,669.1 ms for the candidate).

[v47-expanded-a](v47-expanded-a.csv) · [v47-expanded-b](v47-expanded-b.csv)

