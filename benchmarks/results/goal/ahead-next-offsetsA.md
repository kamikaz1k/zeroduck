### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 490.77 | 1076.09 | 499.90 | 1.05× | 2.34× | 12/20 | 19/20 |
| report-Q15-100 | 408.33 | 693.48 | 442.42 | 0.96× | 1.63× | 9/20 | 18/20 |
| Q6 distinct phrases | 278.00 | 452.42 | 241.57 | 1.11× | 1.88× | 17/20 | 19/20 |
| Q13 phrase ranking | 283.81 | 424.17 | 252.93 | 1.10× | 1.63× | 15/20 | 20/20 |
| report-Q11-100 | 54.20 | 138.60 | 56.96 | 0.97× | 2.34× | 9/20 | 20/20 |
| report-Q14-8 | 47.05 | 80.08 | 46.79 | 1.00× | 1.67× | 10/20 | 20/20 |
| report-Q15-8 | 49.11 | 60.46 | 49.45 | 1.01× | 1.20× | 11/20 | 20/20 |
| phrases8 | 29.18 | 40.14 | 29.91 | 0.98× | 1.31× | 8/20 | 19/20 |
| top8 | 33.59 | 44.06 | 34.23 | 1.00× | 1.26× | 10/20 | 20/20 |
| Q37 URL ranking | 29.15 | 63.57 | 28.93 | 1.01× | 2.12× | 11/20 | 20/20 |
| Q38 Title ranking | 13.11 | 34.58 | 13.05 | 1.02× | 2.59× | 11/20 | 20/20 |
| exact-URL-8 | 110.18 | 166.79 | 120.64 | 0.99× | 1.36× | 8/20 | 18/20 |
| exact-Title-8 | 137.53 | 195.10 | 142.81 | 1.01× | 1.44× | 10/20 | 15/20 |
| short-collisions-exact | 3.98 | 4.05 | 3.83 | 1.03× | 1.15× | 11/20 | 12/20 |
| mix-high | 17.30 | 12.37 | 17.61 | 0.98× | 0.65× | 8/20 | 2/20 |
| mix-low | 19.04 | 12.88 | 16.67 | 1.01× | 0.76× | 11/20 | 3/20 |
| mix-many | 19.92 | 14.41 | 18.71 | 1.00× | 0.70× | 10/20 | 1/20 |
| composite-one | 19.11 | 18.07 | 18.64 | 1.00× | 0.94× | 11/20 | 4/20 |
| composite-hot | 6.05 | 7.49 | 5.95 | 1.04× | 1.23× | 13/20 | 19/20 |
| composite-wide | 27.32 | 19.43 | 25.90 | 0.98× | 0.69× | 10/20 | 0/20 |
| distinct-one | 22.34 | 28.31 | 22.63 | 0.99× | 1.23× | 7/20 | 19/20 |
| distinct-wide | 10.50 | 18.64 | 10.61 | 1.03× | 1.74× | 13/20 | 20/20 |
| distinct-hot | 9.36 | 19.01 | 9.79 | 1.01× | 2.02× | 10/20 | 20/20 |
| distinct-sparse | 5.78 | 6.53 | 5.82 | 1.00× | 1.11× | 9/20 | 19/20 |
| self-many-exact | 27.97 | 38.06 | 29.70 | 0.95× | 1.29× | 3/20 | 19/20 |
| self-many-group | 48.17 | 44.68 | 49.77 | 0.97× | 0.91× | 8/20 | 3/20 |
| self-hot-group | 13.59 | 20.51 | 14.21 | 0.96× | 1.42× | 5/20 | 20/20 |
| self-spread-group | 15.92 | 24.14 | 15.87 | 1.00× | 1.58× | 10/20 | 20/20 |
| self-dict-group | 4.08 | 6.83 | 4.26 | 0.98× | 1.60× | 9/20 | 20/20 |
| large-4-exact | 54.95 | 41.40 | 53.56 | 1.00× | 0.74× | 10/20 | 3/20 |
| large-8-exact | 127.04 | 80.21 | 108.25 | 1.18× | 0.72× | 19/20 | 1/20 |
| large-17-group | 401.97 | 243.42 | 328.05 | 1.22× | 0.70× | 16/20 | 1/20 |
| large-27-exact | 832.38 | 373.42 | 788.21 | 1.07× | 0.45× | 14/20 | 2/20 |

[offsets48-a](offsets48-a.csv)

