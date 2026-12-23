### tail-pack versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-many | 5389.25 | 27.26 | 24.83 | 220.83× | 1.16× | 8/8 | 5/8 |
| mix-high | 14.64 | 10.76 | 15.08 | 0.96× | 0.71× | 3/8 | 0/8 |
| mix-long | 16.96 | 17.09 | 15.83 | 1.07× | 0.99× | 6/8 | 4/8 |
| mix-low | 15.24 | 10.91 | 15.90 | 0.99× | 0.66× | 4/8 | 0/8 |
| mix-dense | 10.12 | 5.45 | 10.08 | 0.99× | 0.55× | 3/8 | 0/8 |
| mix-both | 14.29 | 9.82 | 14.37 | 0.99× | 0.69× | 3/8 | 0/8 |
| composite-wide | 32.80 | 19.11 | 32.42 | 0.95× | 0.58× | 3/8 | 0/8 |
| self-dict-group | 3.55 | 6.17 | 4.27 | 0.86× | 1.43× | 0/8 | 8/8 |
| self-hot-group | 13.96 | 19.47 | 14.46 | 0.98× | 1.34× | 4/8 | 8/8 |
| self-spread-group | 12.40 | 18.87 | 12.22 | 1.02× | 1.56× | 6/8 | 8/8 |
| phrases8 | 30.28 | 36.00 | 30.20 | 1.00× | 1.15× | 5/8 | 8/8 |
| top8 | 36.45 | 38.57 | 35.80 | 0.99× | 1.12× | 3/8 | 7/8 |
| Q37 URL ranking | 27.00 | 55.94 | 27.46 | 0.99× | 2.07× | 3/8 | 8/8 |
| Q38 Title ranking | 12.57 | 31.79 | 12.42 | 0.99× | 2.54× | 3/8 | 8/8 |

[tails46](tails46.csv)

