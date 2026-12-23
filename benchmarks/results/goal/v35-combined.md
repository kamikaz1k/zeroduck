### v35 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | DuckDB | v35 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 39.31 | 15.99 | 2.30× | 20/20 |
| Hits regions | 13.53 | 7.79 | 1.74× | 19/20 |
| SF10 lineitem | 159.36 | 75.99 | 2.11× | 20/20 |
| Q2 count | 31.42 | 3.97 | 7.45× | 20/20 |
| Q8 grouped count | 32.51 | 3.44 | 9.15× | 20/20 |
| URL nonempty | 63.01 | 35.54 | 1.80× | 20/20 |
| Title nonempty | 136.36 | 89.59 | 1.42× | 19/20 |
| Model nonempty | 16.08 | 5.02 | 3.26× | 19/20 |
| Q37 URL ranking | 64.96 | 52.39 | 1.27× | 18/20 |
| Q38 Title ranking | 36.02 | 20.83 | 1.75× | 20/20 |
| Q5 distinct users | 469.34 | 295.50 | 1.45× | 19/20 |
| Q6 distinct phrases | 466.39 | 541.97 | 0.92× | 6/20 |
| Q13 phrase ranking | 435.10 | 632.62 | 0.75× | 1/20 |
| Q21 URL contains | 1370.34 | 471.28 | 2.78× | 20/20 |

The geometric mean against DuckDB was **2.09×**. The candidate won 12 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.48× (3,333.7 ms for DuckDB and 2,251.9 ms for the candidate).

[v35-direct](v35-direct.csv) · [v35-direct-reverse](v35-direct-reverse.csv)

