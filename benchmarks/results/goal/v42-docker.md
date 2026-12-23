### v42 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 41.59 | 47.10 | 13.91 | 2.97× | 3.46× | 12/12 | 12/12 |
| Hits regions | 10.96 | 13.86 | 7.50 | 1.40× | 1.83× | 12/12 | 12/12 |
| SF10 lineitem | 131.06 | 214.75 | 53.20 | 2.45× | 4.13× | 12/12 | 12/12 |
| Q2 count | 41.79 | 51.87 | 18.25 | 2.27× | 2.81× | 12/12 | 12/12 |
| Q8 grouped count | 41.53 | 52.76 | 18.97 | 2.15× | 2.78× | 12/12 | 12/12 |
| URL nonempty | 47.68 | 96.33 | 10.62 | 4.46× | 9.02× | 12/12 | 12/12 |
| Title nonempty | 90.55 | 200.94 | 45.29 | 2.09× | 4.37× | 11/12 | 12/12 |
| Model nonempty | 4.09 | 5.83 | 1.74 | 2.26× | 3.66× | 12/12 | 12/12 |
| Q37 URL ranking | 110.93 | 105.85 | 40.75 | 2.76× | 2.61× | 12/12 | 12/12 |
| Q38 Title ranking | 60.40 | 59.14 | 23.64 | 2.57× | 2.55× | 12/12 | 12/12 |
| Q5 distinct users | 590.02 | 510.66 | 210.66 | 2.90× | 2.35× | 12/12 | 12/12 |
| Q6 distinct phrases | 819.13 | 619.32 | 433.42 | 1.74× | 1.54× | 11/12 | 11/12 |
| Q13 phrase ranking | 809.12 | 679.06 | 504.45 | 1.68× | 1.35× | 11/12 | 10/12 |
| Q21 URL contains | 1853.36 | 2459.32 | 1095.68 | 1.51× | 2.16× | 11/12 | 12/12 |

The geometric mean against DuckDB was **2.83×** (1.23× for v32). The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.06× (5,116.8 ms for DuckDB and 2,478.1 ms for the candidate).

[v42-docker-a](v42-docker-a.csv) · [v42-docker-b](v42-docker-b.csv)

