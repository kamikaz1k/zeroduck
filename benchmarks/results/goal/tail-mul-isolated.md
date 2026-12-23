### tail-mul versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-many | 5389.25 | 27.26 | 23.95 | 236.69× | 1.01× | 8/8 | 4/8 |
| mix-high | 14.64 | 10.76 | 14.46 | 1.00× | 0.74× | 3/8 | 0/8 |
| mix-long | 16.96 | 17.09 | 15.68 | 1.03× | 0.98× | 4/8 | 4/8 |
| mix-low | 15.24 | 10.91 | 15.45 | 1.00× | 0.69× | 2/8 | 0/8 |
| mix-dense | 10.12 | 5.45 | 10.26 | 0.98× | 0.55× | 2/8 | 0/8 |
| mix-both | 14.29 | 9.82 | 14.36 | 0.98× | 0.69× | 3/8 | 0/8 |
| composite-wide | 32.80 | 19.11 | 33.11 | 0.89× | 0.55× | 2/8 | 0/8 |
| self-dict-group | 3.55 | 6.17 | 3.58 | 0.98× | 1.69× | 3/8 | 8/8 |
| self-hot-group | 13.96 | 19.47 | 14.20 | 0.98× | 1.35× | 4/8 | 8/8 |
| self-spread-group | 12.40 | 18.87 | 12.54 | 0.98× | 1.47× | 2/8 | 8/8 |
| phrases8 | 30.28 | 36.00 | 30.55 | 1.00× | 1.19× | 4/8 | 7/8 |
| top8 | 36.45 | 38.57 | 35.34 | 0.98× | 1.10× | 3/8 | 7/8 |
| Q37 URL ranking | 27.00 | 55.94 | 26.93 | 0.98× | 2.01× | 2/8 | 8/8 |
| Q38 Title ranking | 12.57 | 31.79 | 12.21 | 1.02× | 2.54× | 6/8 | 8/8 |

[tails46](tails46.csv)

