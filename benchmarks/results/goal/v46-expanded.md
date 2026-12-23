### v46 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v46 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 35.10 | 12.74 | 2.62× | 15/16 |
| Hits regions | 10.05 | 5.01 | 2.01× | 16/16 |
| SF10 lineitem | 119.66 | 44.53 | 2.53× | 16/16 |
| Q2 count | 32.12 | 4.33 | 7.29× | 16/16 |
| Q8 grouped count | 28.75 | 3.18 | 9.05× | 16/16 |
| URL nonempty | 50.77 | 23.50 | 2.08× | 16/16 |
| Title nonempty | 87.01 | 50.25 | 1.64× | 16/16 |
| Model nonempty | 5.25 | 1.29 | 4.03× | 16/16 |
| Q37 URL ranking | 60.90 | 27.13 | 2.12× | 16/16 |
| Q38 Title ranking | 33.85 | 12.62 | 2.66× | 16/16 |
| Q5 distinct users | 319.99 | 119.15 | 2.76× | 16/16 |
| Q6 distinct phrases | 473.60 | 309.17 | 1.55× | 13/16 |
| Q13 phrase ranking | 445.69 | 320.82 | 1.37× | 13/16 |
| Q21 URL contains | 1381.48 | 441.79 | 2.96× | 16/16 |
| Q9 distinct users by region | 482.00 | 280.65 | 1.68× | 14/16 |
| Q11 distinct users by model | 121.19 | 56.28 | 2.16× | 16/16 |
| Q14 distinct users by phrase | 950.29 | 483.81 | 1.92× | 15/16 |
| Q15 engine and phrase ranking | 702.09 | 490.45 | 1.39× | 14/16 |

The geometric mean against DuckDB was **2.47×**. The candidate won 18 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 1.99× (5,339.8 ms for DuckDB and 2,686.7 ms for the candidate).

[v46-expanded-a](v46-expanded-a.csv) · [v46-expanded-b](v46-expanded-b.csv)

