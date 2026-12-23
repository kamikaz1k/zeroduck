### keys-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 523.74 | 762.09 | 461.77 | 1.12× | 1.39× | 5/8 | 7/8 |
| report-Q15-8 | 57.48 | 63.96 | 57.12 | 1.01× | 1.08× | 4/8 | 6/8 |
| composite-sparse | 6.06 | 6.36 | 6.01 | 0.99× | 1.06× | 4/8 | 6/8 |
| composite-one | 19.71 | 16.88 | 19.68 | 1.02× | 0.86× | 6/8 | 0/8 |
| composite-wide | 31.16 | 18.19 | 25.44 | 1.22× | 0.70× | 7/8 | 0/8 |
| composite-hot | 5.58 | 7.15 | 5.94 | 0.93× | 1.19× | 3/8 | 7/8 |
| mix-long | 17.44 | 18.82 | 17.02 | 0.99× | 0.97× | 4/8 | 4/8 |
| mix-both | 15.42 | 10.53 | 15.28 | 1.02× | 0.66× | 5/8 | 1/8 |
| mix-high | 16.21 | 11.62 | 15.57 | 1.08× | 0.70× | 6/8 | 0/8 |
| mix-low | 14.78 | 10.96 | 15.05 | 0.98× | 0.70× | 3/8 | 0/8 |
| mix-dense | 11.29 | 5.62 | 10.63 | 1.03× | 0.53× | 5/8 | 0/8 |

[mixconfirm46](mixconfirm46.csv)

