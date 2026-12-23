### v40 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v40 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 31.49 | 12.05 | 2.65× | 20/20 |
| Hits regions | 9.47 | 4.65 | 1.98× | 20/20 |
| SF10 lineitem | 124.28 | 46.41 | 2.59× | 20/20 |
| Q2 count | 29.35 | 4.06 | 7.17× | 20/20 |
| Q8 grouped count | 31.89 | 3.62 | 8.60× | 20/20 |
| URL nonempty | 52.88 | 10.58 | 4.92× | 20/20 |
| Title nonempty | 81.63 | 38.33 | 2.10× | 20/20 |
| Model nonempty | 4.02 | 0.98 | 4.03× | 20/20 |
| Q37 URL ranking | 58.59 | 28.41 | 2.04× | 20/20 |
| Q38 Title ranking | 35.85 | 13.37 | 2.62× | 20/20 |
| Q5 distinct users | 323.80 | 120.36 | 2.74× | 19/20 |
| Q6 distinct phrases | 412.97 | 329.38 | 1.30× | 17/20 |
| Q13 phrase ranking | 511.16 | 448.74 | 1.26× | 16/20 |
| Q21 URL contains | 1601.81 | 577.68 | 2.80× | 20/20 |

The geometric mean against DuckDB was **2.85×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.02× (3,309.2 ms for DuckDB and 1,638.6 ms for the candidate).

[v40-a](v40-a.csv) · [v40-b](v40-b.csv)

