### ids-eager versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users1 | 14.92 | 7.77 | 3.63 | 4.13× | 2.13× | 9/9 | 9/9 |
| users4 | 20.39 | 16.68 | 17.78 | 1.20× | 0.97× | 9/9 | 2/9 |
| users8 | 28.45 | 22.39 | 18.70 | 1.53× | 1.26× | 9/9 | 9/9 |
| users16 | 73.50 | 40.49 | 30.71 | 2.34× | 1.30× | 9/9 | 9/9 |
| users32 | 97.16 | 96.70 | 60.01 | 1.63× | 1.58× | 9/9 | 9/9 |
| users64 | 144.92 | 202.91 | 116.06 | 1.27× | 1.73× | 9/9 | 9/9 |
| Q5 distinct users | 206.60 | 287.30 | 178.32 | 1.20× | 1.72× | 8/9 | 9/9 |
| distinct-day | 3.45 | 35.49 | 4.52 | 0.80× | 7.72× | 1/9 | 9/9 |
| distinct-region | 26.71 | 56.37 | 25.65 | 1.03× | 2.20× | 8/9 | 9/9 |
| distinct-counter | 5.75 | 30.84 | 3.59 | 1.61× | 8.50× | 8/9 | 9/9 |
| distinct-quantity | 23.13 | 13.89 | 23.79 | 0.97× | 0.59× | 2/9 | 0/9 |
| distinct-model | 1.22 | 5.62 | 1.19 | 1.02× | 4.77× | 5/9 | 9/9 |
| distinct-discount | 25.07 | 12.67 | 25.57 | 0.98× | 0.46× | 1/9 | 0/9 |
| distinct-width | 4.72 | 5.36 | 5.16 | 0.96× | 1.04× | 2/9 | 6/9 |

[ids-eager](ids-eager.csv)

