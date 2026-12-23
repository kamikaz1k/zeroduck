### v46 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 40.23 | 43.44 | 13.69 | 2.95× | 3.17× | 12/12 | 12/12 |
| Hits regions | 9.87 | 13.00 | 6.90 | 1.38× | 1.79× | 12/12 | 12/12 |
| SF10 lineitem | 130.97 | 222.54 | 53.40 | 2.56× | 4.18× | 12/12 | 12/12 |
| Q2 count | 44.13 | 52.07 | 18.29 | 2.38× | 2.95× | 12/12 | 12/12 |
| Q8 grouped count | 45.38 | 62.23 | 21.99 | 2.04× | 3.12× | 12/12 | 12/12 |
| URL nonempty | 63.20 | 120.25 | 34.69 | 1.93× | 3.76× | 12/12 | 12/12 |
| Title nonempty | 89.76 | 166.30 | 48.64 | 1.90× | 3.34× | 12/12 | 12/12 |
| Model nonempty | 3.67 | 5.92 | 1.73 | 2.00× | 3.48× | 12/12 | 12/12 |
| Q37 URL ranking | 116.91 | 107.79 | 46.32 | 2.59× | 2.51× | 12/12 | 12/12 |
| Q38 Title ranking | 59.20 | 59.42 | 23.59 | 2.46× | 2.59× | 12/12 | 12/12 |
| Q5 distinct users | 615.89 | 496.18 | 221.80 | 2.62× | 2.19× | 12/12 | 12/12 |
| Q6 distinct phrases | 739.09 | 736.59 | 410.34 | 1.80× | 1.94× | 12/12 | 12/12 |
| Q13 phrase ranking | 889.53 | 692.89 | 406.62 | 2.43× | 1.93× | 12/12 | 12/12 |
| Q21 URL contains | 1798.44 | 2631.38 | 1675.86 | 1.12× | 1.57× | 8/12 | 10/12 |

The geometric mean against DuckDB was **2.64×** (1.25× for v32). The candidate won 14 of 14 paired medians and reached 2× on 10. The ratio of summed per-query medians was 1.81× (5,410.0 ms for DuckDB and 2,983.9 ms for the candidate).

[v46-docker-a](v46-docker-a.csv) · [v46-docker-b](v46-docker-b.csv)

