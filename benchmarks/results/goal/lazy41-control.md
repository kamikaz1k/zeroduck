### file-lazy versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 31.51 | 74.78 | 28.99 | 0.91× | 2.58× | 1/4 | 4/4 |
| Q8 grouped count | 18.43 | 53.21 | 21.07 | 0.90× | 2.75× | 0/4 | 3/4 |
| Q37 URL ranking | 136.37 | 134.05 | 54.48 | 2.72× | 2.58× | 3/4 | 3/4 |
| Q38 Title ranking | 45.09 | 57.14 | 25.10 | 1.75× | 2.31× | 4/4 | 4/4 |
| users8 | 63.27 | 55.39 | 16.16 | 3.82× | 3.34× | 4/4 | 4/4 |
| phrases8 | 148.77 | 64.97 | 41.47 | 3.59× | 1.60× | 4/4 | 4/4 |
| top8 | 156.89 | 69.91 | 44.88 | 3.44× | 1.52× | 4/4 | 4/4 |
| google8 | 737.67 | 221.12 | 91.86 | 8.10× | 2.41× | 4/4 | 4/4 |

[lazy41-control](lazy41-control.csv)

