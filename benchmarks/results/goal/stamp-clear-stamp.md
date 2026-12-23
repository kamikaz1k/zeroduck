### stamp-clear versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 247.36 | 460.16 | 249.63 | 1.08× | 1.96× | 25/40 | 35/40 |
| report-Q11-100 | 51.35 | 117.02 | 52.16 | 1.00× | 2.22× | 21/40 | 40/40 |
| report-Q14-100 | 421.24 | 1121.55 | 437.09 | 0.97× | 2.43× | 16/40 | 39/40 |
| report-Q9-8 | 27.71 | 35.59 | 27.65 | 0.99× | 1.30× | 18/40 | 37/40 |
| report-Q11-8 | 10.01 | 13.58 | 9.67 | 1.03× | 1.50× | 25/40 | 39/40 |
| report-Q14-8 | 46.84 | 79.96 | 46.90 | 0.99× | 1.63× | 19/40 | 40/40 |
| pairs-runs | 7.80 | 17.28 | 7.78 | 1.01× | 2.23× | 23/40 | 40/40 |
| pairs-shuffled | 24.16 | 36.55 | 22.42 | 1.09× | 1.51× | 29/40 | 38/40 |
| pairs-taxi | 175.14 | 104.57 | 167.33 | 1.03× | 0.59× | 22/40 | 1/40 |
| pairs-quantity | 621.80 | 607.69 | 607.61 | 1.01× | 0.94× | 20/40 | 14/40 |
| pairs-regions | 22.29 | 19.56 | 21.73 | 1.04× | 0.89× | 29/40 | 5/40 |
| pairs-engine | 20.96 | 36.83 | 19.92 | 1.06× | 1.83× | 33/40 | 39/40 |
| pairs-counter | 15.86 | 32.09 | 15.37 | 1.02× | 2.04× | 27/40 | 40/40 |
| pairs-refresh | 25.20 | 36.47 | 25.14 | 1.04× | 1.45× | 24/40 | 38/40 |
| distinct-wide | 10.06 | 16.91 | 9.18 | 1.07× | 1.93× | 25/40 | 39/40 |
| distinct-sparse | 5.96 | 6.77 | 6.04 | 1.01× | 1.13× | 21/40 | 35/40 |
| distinct-hot | 9.51 | 18.59 | 9.03 | 1.05× | 2.06× | 29/40 | 39/40 |
| users8 | 9.60 | 24.14 | 9.53 | 0.99× | 2.51× | 18/40 | 40/40 |
| distinct-one | 24.01 | 30.13 | 25.05 | 0.99× | 1.22× | 16/40 | 35/40 |
| report-Q15-8 | 48.78 | 58.99 | 48.77 | 1.01× | 1.20× | 24/40 | 37/40 |

[stamp48-a](stamp48-a.csv) · [stamp48-b](stamp48-b.csv)

