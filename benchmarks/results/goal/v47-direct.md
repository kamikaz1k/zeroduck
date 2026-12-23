### v47 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 52.90 | 18.91 | 2.61× | 20/20 |
| Hits regions | 10.43 | 5.00 | 2.03× | 20/20 |
| SF10 lineitem | 154.56 | 57.38 | 2.68× | 20/20 |
| Q2 count | 31.27 | 4.27 | 7.29× | 20/20 |
| Q8 grouped count | 46.83 | 4.69 | 9.42× | 20/20 |
| URL nonempty | 87.01 | 18.65 | 5.78× | 19/20 |
| Title nonempty | 124.32 | 49.18 | 2.36× | 18/20 |
| Model nonempty | 7.03 | 1.51 | 4.37× | 20/20 |
| Q37 URL ranking | 72.51 | 35.69 | 1.97× | 19/20 |
| Q38 Title ranking | 38.84 | 14.57 | 2.68× | 20/20 |
| Q5 distinct users | 368.82 | 138.87 | 2.61× | 18/20 |
| Q6 distinct phrases | 563.33 | 398.56 | 1.28× | 14/20 |
| Q13 phrase ranking | 810.78 | 527.23 | 1.40× | 14/20 |
| Q21 URL contains | 2155.91 | 529.91 | 3.38× | 20/20 |

The geometric mean against DuckDB was **3.00×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.51× (4,524.5 ms for DuckDB and 1,804.4 ms for the candidate).

[v47-direct-a](v47-direct-a.csv) · [v47-direct-b](v47-direct-b.csv)

