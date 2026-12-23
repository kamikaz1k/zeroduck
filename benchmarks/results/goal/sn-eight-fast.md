### sn-eight-fast versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| SF10 lineitem | 58.89 | 111.62 | 54.34 | 1.08× | 2.04× | 7/8 | 8/8 |
| NYC taxi | 13.25 | 30.35 | 13.50 | 0.98× | 2.20× | 2/8 | 8/8 |
| Hits regions | 4.06 | 8.04 | 3.97 | 1.01× | 2.05× | 5/8 | 8/8 |
| Q2 count | 3.32 | 25.74 | 3.57 | 0.96× | 7.66× | 3/8 | 8/8 |
| Q8 grouped count | 3.10 | 27.13 | 3.14 | 0.94× | 8.84× | 2/8 | 8/8 |
| quantity-id-count | 3.16 | 44.96 | 3.17 | 1.00× | 14.31× | 3/8 | 8/8 |
| region-id-count | 2.25 | 5.38 | 2.24 | 1.00× | 2.39× | 4/8 | 8/8 |
| lineitem-low | 56.32 | 77.30 | 52.14 | 1.08× | 1.48× | 8/8 | 8/8 |
| lineitem-high | 58.78 | 91.75 | 54.45 | 1.08× | 1.69× | 7/8 | 8/8 |
| users8 | 13.95 | 35.61 | 14.15 | 1.00× | 2.32× | 4/8 | 8/8 |
| Q5 distinct users | 102.88 | 300.77 | 120.60 | 0.85× | 2.55× | 2/8 | 8/8 |
| Q37 URL ranking | 31.86 | 51.27 | 32.25 | 0.99× | 1.56× | 3/8 | 8/8 |
| Q38 Title ranking | 16.08 | 31.92 | 16.02 | 1.00× | 2.00× | 5/8 | 8/8 |

[sn-eight](sn-eight.csv)

