### composite-offsets versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-8 | 9.18 | 13.38 | 9.02 | 1.00× | 1.50× | 4/8 | 8/8 |
| report-Q14-8 | 51.33 | 77.46 | 48.87 | 1.02× | 1.59× | 5/8 | 7/8 |
| mix-long | 16.45 | 14.63 | 15.83 | 1.03× | 0.93× | 4/8 | 1/8 |
| mix-many | 16.54 | 11.22 | 16.66 | 1.00× | 0.68× | 4/8 | 0/8 |
| mix-both | 14.94 | 10.33 | 14.89 | 1.01× | 0.66× | 4/8 | 0/8 |
| mix-high | 15.04 | 11.54 | 15.21 | 0.95× | 0.70× | 2/8 | 0/8 |
| mix-low | 18.19 | 13.94 | 16.65 | 1.09× | 0.70× | 5/8 | 2/8 |
| mix-dense | 10.97 | 5.89 | 10.69 | 1.03× | 0.53× | 7/8 | 0/8 |
| composite-hot | 7.53 | 9.43 | 7.12 | 1.02× | 1.30× | 5/8 | 7/8 |
| composite-sparse | 5.37 | 5.97 | 5.65 | 0.94× | 1.06× | 3/8 | 5/8 |
| composite-one | 19.22 | 18.58 | 21.28 | 0.98× | 0.92× | 4/8 | 2/8 |
| composite-wide | 28.70 | 18.77 | 32.15 | 0.96× | 0.67× | 1/8 | 0/8 |
| report-Q15-8 | 55.11 | 62.46 | 50.56 | 1.09× | 1.23× | 7/8 | 8/8 |
| report-Q15-100 | 384.80 | 555.44 | 347.29 | 1.12× | 1.59× | 6/8 | 8/8 |

[solo47-b](solo47-b.csv)

