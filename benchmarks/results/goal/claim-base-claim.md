### claim-base versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 394.13 | 639.84 | 382.13 | 1.04× | 1.70× | 14/24 | 22/24 |
| report-Q15-8 | 49.35 | 58.04 | 48.62 | 0.98× | 1.17× | 10/24 | 22/24 |
| mix-high | 17.17 | 11.94 | 18.36 | 1.02× | 0.64× | 14/24 | 1/24 |
| mix-dense | 10.59 | 5.48 | 10.73 | 0.98× | 0.51× | 9/24 | 0/24 |
| mix-low | 18.78 | 12.58 | 17.44 | 1.03× | 0.64× | 14/24 | 1/24 |
| mix-long | 17.21 | 18.11 | 16.85 | 1.01× | 1.09× | 14/24 | 16/24 |
| mix-many | 19.28 | 12.77 | 18.99 | 1.02× | 0.66× | 15/24 | 0/24 |
| mix-both | 16.86 | 10.96 | 16.74 | 1.01× | 0.62× | 14/24 | 2/24 |
| composite-one | 21.41 | 22.15 | 21.38 | 0.95× | 0.96× | 10/24 | 10/24 |
| composite-sparse | 5.25 | 6.08 | 5.26 | 1.01× | 1.17× | 13/24 | 21/24 |
| composite-wide | 26.85 | 19.03 | 26.03 | 0.99× | 0.71× | 9/24 | 2/24 |
| composite-hot | 6.66 | 7.62 | 6.43 | 1.03× | 1.19× | 18/24 | 23/24 |
| Q6 distinct phrases | 268.29 | 432.48 | 263.27 | 1.04× | 1.64× | 14/24 | 24/24 |
| Q13 phrase ranking | 288.19 | 491.12 | 281.06 | 1.06× | 1.63× | 13/24 | 24/24 |
| report-Q14-100 | 433.65 | 1087.30 | 467.48 | 1.01× | 2.28× | 13/24 | 23/24 |
| report-Q11-100 | 50.54 | 135.47 | 52.62 | 0.98× | 2.49× | 10/24 | 24/24 |
| report-Q9-100 | 250.80 | 478.92 | 242.38 | 1.00× | 1.88× | 11/24 | 23/24 |
| Q37 URL ranking | 28.05 | 58.62 | 27.34 | 1.03× | 2.09× | 15/24 | 24/24 |
| Q38 Title ranking | 12.87 | 34.14 | 12.91 | 1.00× | 2.64× | 12/24 | 24/24 |
| self-many-group | 50.85 | 46.67 | 49.79 | 1.00× | 0.92× | 12/24 | 7/24 |
| exact-URL-8 | 116.28 | 157.47 | 119.00 | 1.00× | 1.32× | 12/24 | 22/24 |
| distinct-hot | 10.13 | 19.80 | 10.14 | 1.00× | 1.96× | 11/24 | 24/24 |
| pairs-runs | 7.65 | 17.26 | 7.76 | 1.00× | 2.20× | 13/24 | 24/24 |
| pairs-taxi | 188.44 | 112.95 | 195.20 | 0.97× | 0.56× | 8/24 | 1/24 |

[claim48-a](claim48-a.csv) · [claim48-b](claim48-b.csv)

