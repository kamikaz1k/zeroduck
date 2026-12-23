### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 4.21 | 31.06 | 4.18 | 0.96× | 7.43× | 10/24 | 24/24 |
| Q8 grouped count | 3.64 | 32.17 | 3.49 | 1.00× | 9.46× | 12/24 | 24/24 |
| Q37 URL ranking | 30.41 | 63.22 | 31.69 | 1.03× | 2.11× | 13/24 | 24/24 |
| Q38 Title ranking | 13.94 | 35.79 | 13.73 | 1.02× | 2.65× | 13/24 | 24/24 |
| Q5 distinct users | 123.05 | 365.87 | 125.09 | 0.97× | 2.76× | 9/24 | 24/24 |
| Q6 distinct phrases | 353.57 | 527.95 | 314.88 | 1.22× | 1.66× | 16/24 | 24/24 |
| Q13 phrase ranking | 289.15 | 471.28 | 277.60 | 1.05× | 1.68× | 15/24 | 21/24 |
| Q21 URL contains | 408.69 | 1302.81 | 383.00 | 1.04× | 3.26× | 14/24 | 24/24 |
| report-Q9-100 | 217.83 | 425.38 | 214.98 | 1.01× | 1.91× | 13/24 | 23/24 |
| report-Q14-100 | 406.56 | 1022.78 | 421.67 | 1.02× | 2.50× | 15/24 | 23/24 |
| report-Q15-100 | 382.82 | 592.06 | 396.71 | 1.01× | 1.52× | 13/24 | 21/24 |
| URL nonempty | 10.59 | 50.09 | 10.50 | 1.01× | 4.60× | 16/24 | 24/24 |
| Title nonempty | 37.54 | 81.91 | 38.26 | 0.99× | 2.11× | 7/24 | 24/24 |
| NYC taxi | 14.07 | 38.42 | 13.83 | 1.07× | 2.87× | 14/24 | 23/24 |
| SF10 lineitem | 48.41 | 129.50 | 49.80 | 0.98× | 2.71× | 11/24 | 24/24 |

[read48-a](read48-a.csv) · [read48-b](read48-b.csv)

