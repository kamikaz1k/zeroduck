### find-word versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| find-url | 45.19 | 141.68 | 45.78 | 1.10× | 3.34× | 6/9 | 9/9 |
| find-byte | 30.10 | 99.28 | 30.40 | 1.00× | 3.10× | 3/9 | 9/9 |
| find-pair | 54.25 | 207.28 | 56.22 | 1.02× | 4.80× | 6/9 | 9/9 |
| find-common | 32.55 | 102.37 | 32.72 | 0.97× | 2.90× | 2/9 | 9/9 |
| find-rare | 43.06 | 142.83 | 35.35 | 1.12× | 3.79× | 8/9 | 9/9 |
| find-encoded | 57.90 | 138.30 | 37.66 | 1.38× | 3.44× | 8/9 | 9/9 |
| find-title | 67.58 | 295.98 | 63.50 | 1.08× | 4.56× | 6/9 | 9/9 |
| find-utf8 | 72.62 | 639.05 | 65.34 | 1.08× | 9.25× | 5/9 | 9/9 |
| Q21 URL contains | 580.50 | 1470.05 | 609.99 | 0.84× | 2.58× | 4/9 | 9/9 |

[find-words](find-words.csv)

