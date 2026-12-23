### v44 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v44 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 49.68 | 18.16 | 2.70× | 15/16 |
| Hits regions | 9.05 | 4.32 | 2.04× | 16/16 |
| SF10 lineitem | 120.70 | 48.82 | 2.61× | 16/16 |
| Q2 count | 27.19 | 3.67 | 7.54× | 16/16 |
| Q8 grouped count | 28.38 | 3.36 | 8.50× | 16/16 |
| URL nonempty | 51.66 | 11.55 | 4.66× | 16/16 |
| Title nonempty | 83.14 | 37.75 | 2.13× | 16/16 |
| Model nonempty | 4.31 | 0.96 | 4.41× | 16/16 |
| Q37 URL ranking | 56.31 | 27.47 | 2.09× | 16/16 |
| Q38 Title ranking | 35.23 | 12.98 | 2.69× | 16/16 |
| Q5 distinct users | 319.66 | 118.38 | 2.75× | 16/16 |
| Q6 distinct phrases | 443.05 | 311.88 | 1.33× | 16/16 |
| Q13 phrase ranking | 465.85 | 370.81 | 1.35× | 13/16 |
| Q21 URL contains | 1309.95 | 466.01 | 2.70× | 16/16 |
| Q9 distinct users by region | 417.90 | 299.57 | 1.40× | 14/16 |
| Q11 distinct users by model | 137.77 | 87.36 | 1.37× | 15/16 |
| Q14 distinct users by phrase | 926.41 | 712.10 | 1.30× | 13/16 |
| Q15 engine and phrase ranking | 565.94 | 589.58 | 0.99× | 7/16 |

The geometric mean against DuckDB was **2.41×**. The candidate won 17 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 1.62× (5,052.2 ms for DuckDB and 3,124.7 ms for the candidate).

[v44-expanded-a](v44-expanded-a.csv) · [v44-expanded-b](v44-expanded-b.csv)

