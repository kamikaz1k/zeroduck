### v43 versus DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v43 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 37.64 | 12.89 | 2.73× | 8/8 |
| Hits regions | 18.95 | 9.69 | 2.07× | 8/8 |
| SF10 lineitem | 178.86 | 69.44 | 2.44× | 8/8 |
| Q2 count | 29.63 | 4.34 | 7.20× | 8/8 |
| Q8 grouped count | 28.85 | 3.95 | 7.95× | 8/8 |
| URL nonempty | 64.55 | 12.33 | 4.43× | 8/8 |
| Title nonempty | 109.71 | 43.00 | 2.53× | 8/8 |
| Model nonempty | 4.88 | 1.15 | 3.88× | 8/8 |
| Q37 URL ranking | 61.54 | 30.77 | 2.07× | 7/8 |
| Q38 Title ranking | 64.88 | 20.73 | 2.82× | 8/8 |
| Q5 distinct users | 569.10 | 290.50 | 2.13× | 8/8 |
| Q6 distinct phrases | 805.64 | 501.19 | 1.17× | 5/8 |
| Q13 phrase ranking | 644.16 | 446.36 | 1.23× | 6/8 |
| Q21 URL contains | 1259.51 | 454.08 | 2.76× | 8/8 |
| Q9 distinct users by region | 510.99 | 938.34 | 0.48× | 0/8 |
| Q11 distinct users by model | 122.62 | 162.58 | 0.74× | 0/8 |
| Q14 distinct users by phrase | 997.19 | 1388.65 | 0.71× | 3/8 |
| Q15 engine and phrase ranking | 659.60 | 1144.57 | 0.52× | 0/8 |

The geometric mean against DuckDB was **1.98×**. The candidate won 14 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 1.11× (6,168.3 ms for DuckDB and 5,534.6 ms for the candidate).

[v43-expanded-a](v43-expanded-a.csv) · [v43-expanded-b](v43-expanded-b.csv)

