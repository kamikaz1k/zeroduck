### v35 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | DuckDB | v35 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 32.14 | 13.93 | 2.30× | 10/10 |
| Hits regions | 17.75 | 10.06 | 1.82× | 9/10 |
| SF10 lineitem | 162.58 | 81.79 | 2.02× | 10/10 |
| Q2 count | 28.26 | 3.67 | 7.67× | 10/10 |
| Q8 grouped count | 28.96 | 3.20 | 9.15× | 10/10 |
| URL nonempty | 53.03 | 32.92 | 1.74× | 10/10 |
| Title nonempty | 89.06 | 70.27 | 1.35× | 10/10 |
| Model nonempty | 15.43 | 3.92 | 3.82× | 10/10 |
| Q37 URL ranking | 64.06 | 51.00 | 1.26× | 8/10 |
| Q38 Title ranking | 35.35 | 20.96 | 1.75× | 10/10 |
| Q5 distinct users | 421.61 | 333.01 | 1.41× | 9/10 |
| Q6 distinct phrases | 429.46 | 451.32 | 0.92× | 3/10 |
| Q13 phrase ranking | 375.87 | 596.28 | 0.70× | 0/10 |
| Q21 URL contains | 1190.86 | 418.85 | 2.83× | 10/10 |

The geometric mean against DuckDB was **2.09×**. The candidate won 12 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.41× (2,944.4 ms for DuckDB and 2,091.2 ms for the candidate).

[v35-direct-reverse](v35-direct-reverse.csv)

