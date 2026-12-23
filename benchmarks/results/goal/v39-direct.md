### v39 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v39 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 27.92 | 10.14 | 2.77× | 20/20 |
| Hits regions | 9.23 | 4.26 | 2.14× | 20/20 |
| SF10 lineitem | 108.36 | 41.41 | 2.62× | 20/20 |
| Q2 count | 25.55 | 3.55 | 7.52× | 20/20 |
| Q8 grouped count | 26.74 | 3.12 | 8.97× | 20/20 |
| URL nonempty | 48.39 | 10.43 | 4.47× | 20/20 |
| Title nonempty | 77.23 | 36.60 | 2.05× | 20/20 |
| Model nonempty | 3.99 | 1.06 | 4.08× | 20/20 |
| Q37 URL ranking | 52.44 | 33.81 | 1.53× | 20/20 |
| Q38 Title ranking | 32.53 | 16.15 | 2.02× | 20/20 |
| Q5 distinct users | 314.65 | 128.30 | 2.68× | 20/20 |
| Q6 distinct phrases | 357.42 | 270.50 | 1.31× | 18/20 |
| Q13 phrase ranking | 387.28 | 350.67 | 1.20× | 18/20 |
| Q21 URL contains | 1252.92 | 414.37 | 2.80× | 20/20 |

The geometric mean against DuckDB was **2.75×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.06× (2,724.6 ms for DuckDB and 1,324.4 ms for the candidate).

[v39-a](v39-a.csv) · [v39-b](v39-b.csv)

