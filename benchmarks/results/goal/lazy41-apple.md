### file-lazy versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 25.08 | 45.59 | 19.19 | 1.19× | 2.39× | 2/4 | 4/4 |
| Q8 grouped count | 16.50 | 44.53 | 16.76 | 0.96× | 2.70× | 1/4 | 4/4 |
| Q37 URL ranking | 129.27 | 95.15 | 40.01 | 3.29× | 2.38× | 4/4 | 4/4 |
| Q38 Title ranking | 42.11 | 47.90 | 23.03 | 1.82× | 2.10× | 4/4 | 4/4 |
| users8 | 56.77 | 29.72 | 15.74 | 3.74× | 1.94× | 4/4 | 4/4 |
| phrases8 | 136.75 | 48.87 | 36.93 | 3.68× | 1.32× | 4/4 | 4/4 |
| top8 | 145.24 | 47.43 | 42.03 | 3.48× | 1.14× | 4/4 | 3/4 |
| google8 | 712.30 | 174.82 | 83.32 | 8.69× | 1.98× | 4/4 | 4/4 |

[lazy41-apple](lazy41-apple.csv)

