### claim-both versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 394.13 | 639.84 | 397.17 | 0.98× | 1.59× | 10/24 | 22/24 |
| report-Q15-8 | 49.35 | 58.04 | 48.37 | 1.01× | 1.20× | 13/24 | 24/24 |
| mix-high | 17.17 | 11.94 | 17.15 | 0.97× | 0.62× | 12/24 | 2/24 |
| mix-dense | 10.59 | 5.48 | 10.79 | 1.01× | 0.50× | 14/24 | 0/24 |
| mix-low | 18.78 | 12.58 | 18.40 | 1.01× | 0.71× | 13/24 | 3/24 |
| mix-long | 17.21 | 18.11 | 17.40 | 0.98× | 1.05× | 10/24 | 13/24 |
| mix-many | 19.28 | 12.77 | 18.18 | 1.13× | 0.68× | 16/24 | 0/24 |
| mix-both | 16.86 | 10.96 | 15.45 | 1.03× | 0.64× | 16/24 | 3/24 |
| composite-one | 21.41 | 22.15 | 20.09 | 1.00× | 1.00× | 12/24 | 11/24 |
| composite-sparse | 5.25 | 6.08 | 5.54 | 0.95× | 1.11× | 7/24 | 18/24 |
| composite-wide | 26.85 | 19.03 | 25.64 | 1.03× | 0.73× | 16/24 | 3/24 |
| composite-hot | 6.66 | 7.62 | 6.63 | 1.05× | 1.18× | 13/24 | 22/24 |
| Q6 distinct phrases | 268.29 | 432.48 | 260.48 | 1.03× | 1.62× | 14/24 | 24/24 |
| Q13 phrase ranking | 288.19 | 491.12 | 272.14 | 0.97× | 1.64× | 11/24 | 21/24 |
| report-Q14-100 | 433.65 | 1087.30 | 454.90 | 1.04× | 2.30× | 14/24 | 24/24 |
| report-Q11-100 | 50.54 | 135.47 | 53.07 | 0.97× | 2.49× | 6/24 | 24/24 |
| report-Q9-100 | 250.80 | 478.92 | 242.27 | 0.91× | 1.93× | 9/24 | 21/24 |
| Q37 URL ranking | 28.05 | 58.62 | 28.09 | 1.02× | 2.09× | 18/24 | 24/24 |
| Q38 Title ranking | 12.87 | 34.14 | 13.08 | 0.99× | 2.60× | 12/24 | 24/24 |
| self-many-group | 50.85 | 46.67 | 49.87 | 1.04× | 0.95× | 16/24 | 7/24 |
| exact-URL-8 | 116.28 | 157.47 | 123.08 | 0.98× | 1.31× | 10/24 | 21/24 |
| distinct-hot | 10.13 | 19.80 | 9.94 | 0.99× | 1.98× | 10/24 | 24/24 |
| pairs-runs | 7.65 | 17.26 | 7.64 | 1.00× | 2.33× | 12/24 | 24/24 |
| pairs-taxi | 188.44 | 112.95 | 191.30 | 1.00× | 0.57× | 12/24 | 0/24 |

[claim48-a](claim48-a.csv) · [claim48-b](claim48-b.csv)

