### v46 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v46 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 34.28 | 13.49 | 2.63× | 8/8 |
| Hits regions | 8.91 | 4.09 | 2.02× | 8/8 |
| SF10 lineitem | 124.36 | 49.39 | 2.55× | 8/8 |
| Q2 count | 48.78 | 18.77 | 2.64× | 8/8 |
| Q8 grouped count | 53.07 | 16.54 | 3.07× | 8/8 |
| URL nonempty | 58.91 | 25.77 | 2.17× | 8/8 |
| Title nonempty | 82.55 | 47.35 | 1.67× | 8/8 |
| Model nonempty | 4.18 | 0.97 | 4.08× | 8/8 |
| Q37 URL ranking | 78.95 | 39.20 | 1.97× | 8/8 |
| Q38 Title ranking | 50.03 | 23.56 | 1.98× | 8/8 |
| Q5 distinct users | 354.06 | 252.55 | 1.55× | 7/8 |
| Q6 distinct phrases | 517.02 | 465.01 | 1.21× | 5/8 |
| Q13 phrase ranking | 527.12 | 456.57 | 1.23× | 7/8 |
| Q21 URL contains | 1987.79 | 1339.33 | 1.31× | 5/8 |

The geometric mean against DuckDB was **2.02×**. The candidate won 14 of 14 paired medians and reached 2× on 7. The ratio of summed per-query medians was 1.43× (3,930.0 ms for DuckDB and 2,752.6 ms for the candidate).

[v46-mounted-a](v46-mounted-a.csv) · [v46-mounted-b](v46-mounted-b.csv)

