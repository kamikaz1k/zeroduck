### v45 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v45 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 36.07 | 13.35 | 2.66× | 16/16 |
| Hits regions | 15.20 | 6.73 | 2.18× | 16/16 |
| SF10 lineitem | 130.84 | 46.79 | 2.81× | 16/16 |
| Q2 count | 35.24 | 4.68 | 7.52× | 16/16 |
| Q8 grouped count | 32.25 | 3.67 | 8.90× | 16/16 |
| URL nonempty | 56.98 | 11.29 | 5.02× | 16/16 |
| Title nonempty | 101.79 | 46.07 | 2.24× | 16/16 |
| Model nonempty | 4.30 | 0.97 | 4.44× | 16/16 |
| Q37 URL ranking | 55.95 | 26.12 | 2.10× | 15/16 |
| Q38 Title ranking | 37.15 | 14.09 | 2.57× | 16/16 |
| Q5 distinct users | 375.30 | 132.39 | 2.95× | 16/16 |
| Q6 distinct phrases | 731.10 | 843.06 | 1.08× | 8/16 |
| Q13 phrase ranking | 456.04 | 375.24 | 1.28× | 13/16 |
| Q21 URL contains | 1341.55 | 464.97 | 2.92× | 16/16 |
| Q9 distinct users by region | 562.67 | 375.83 | 1.52× | 15/16 |
| Q11 distinct users by model | 141.11 | 78.86 | 1.79× | 15/16 |
| Q14 distinct users by phrase | 1038.95 | 562.23 | 1.66× | 15/16 |
| Q15 engine and phrase ranking | 803.81 | 680.14 | 1.13× | 11/16 |

The geometric mean against DuckDB was **2.53×**. The candidate won 18 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 1.62× (5,956.3 ms for DuckDB and 3,686.5 ms for the candidate).

[v45-expanded-a](v45-expanded-a.csv) · [v45-expanded-b](v45-expanded-b.csv)

