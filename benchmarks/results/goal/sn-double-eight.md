### sn-eight-two versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| SF10 lineitem | 62.22 | 125.25 | 54.72 | 1.08× | 2.30× | 9/12 | 12/12 |
| lineitem-low | 56.48 | 81.07 | 51.80 | 1.09× | 1.53× | 12/12 | 12/12 |
| lineitem-high | 59.01 | 90.53 | 54.53 | 1.08× | 1.66× | 9/12 | 12/12 |
| NYC taxi | 13.32 | 30.34 | 12.76 | 1.01× | 2.30× | 7/12 | 12/12 |
| taxi-low | 9.74 | 18.59 | 9.77 | 1.00× | 1.89× | 5/12 | 12/12 |
| taxi-high | 12.25 | 25.39 | 12.20 | 1.00× | 2.09× | 6/12 | 12/12 |
| Hits regions | 5.49 | 8.90 | 5.50 | 1.01× | 1.68× | 7/12 | 12/12 |
| regions-high | 4.00 | 8.49 | 4.07 | 0.98× | 2.01× | 2/12 | 12/12 |
| region-id-count | 2.99 | 5.52 | 2.75 | 1.01× | 2.12× | 6/12 | 12/12 |
| users8 | 13.67 | 27.88 | 13.15 | 1.02× | 2.03× | 8/12 | 12/12 |
| Q5 distinct users | 103.42 | 295.79 | 110.78 | 1.00× | 2.80× | 5/12 | 12/12 |
| Q38 Title ranking | 16.10 | 32.24 | 16.33 | 0.98× | 1.96× | 4/12 | 12/12 |
| Q37 URL ranking | 33.30 | 53.08 | 32.77 | 1.02× | 1.59× | 8/12 | 12/12 |

[sn-double-eight](sn-double-eight.csv)

