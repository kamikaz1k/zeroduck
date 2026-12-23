### ids-batch versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| bin-same-1 | 28.76 | 3.77 | 29.37 | 0.91× | 0.17× | 1/4 | 0/4 |
| bin-same-8 | 51.25 | 4.31 | 4.24 | 11.94× | 0.97× | 4/4 | 2/4 |
| bin-same-32 | 55.08 | 9.58 | 45.19 | 1.23× | 0.22× | 4/4 | 0/4 |
| bin-same-33 | 59.30 | 10.94 | 31.67 | 1.82× | 0.35× | 4/4 | 0/4 |
| bin-same-65 | 60.14 | 15.78 | 62.12 | 0.99× | 0.26× | 2/4 | 0/4 |
| bin-chain | 1.36 | 1.36 | 7.02 | 0.19× | 0.20× | 0/4 | 0/4 |
| bin-plain | 9.83 | 3.77 | 10.37 | 0.98× | 0.36× | 2/4 | 0/4 |
| bin-mixed | 11.52 | 6.74 | 4.58 | 2.46× | 1.46× | 4/4 | 3/4 |
| bin-scatter | 9.51 | 5.41 | 3.73 | 2.47× | 1.45× | 4/4 | 4/4 |
| bin-signed | 13.95 | 5.58 | 3.99 | 3.47× | 1.34× | 4/4 | 4/4 |

[ids-overflow](ids-overflow.csv)

