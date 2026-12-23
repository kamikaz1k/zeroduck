### page-order versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 31.96 | 42.34 | 32.89 | 0.96× | 1.32× | 5/12 | 11/12 |
| phrases8 | 26.69 | 37.30 | 26.20 | 1.02× | 1.40× | 7/12 | 12/12 |
| users8 | 9.18 | 22.83 | 9.12 | 1.01× | 2.57× | 7/12 | 12/12 |
| report-Q15-8 | 50.67 | 59.88 | 50.67 | 0.98× | 1.16× | 5/12 | 10/12 |
| report-Q14-8 | 45.29 | 81.75 | 45.24 | 1.00× | 1.73× | 6/12 | 12/12 |
| report-Q11-8 | 8.18 | 12.98 | 8.19 | 1.01× | 1.53× | 7/12 | 12/12 |
| report-Q9-8 | 23.71 | 33.05 | 23.48 | 1.00× | 1.35× | 6/12 | 12/12 |
| NYC taxi | 10.12 | 29.50 | 10.64 | 1.00× | 2.87× | 6/12 | 12/12 |
| Hits regions | 7.07 | 12.47 | 7.13 | 1.07× | 2.22× | 8/12 | 11/12 |
| Q2 count | 4.11 | 29.30 | 4.04 | 0.99× | 7.45× | 5/12 | 12/12 |
| Q38 Title ranking | 13.62 | 37.72 | 13.70 | 1.00× | 2.66× | 6/12 | 12/12 |
| Q37 URL ranking | 25.02 | 54.95 | 25.89 | 0.98× | 2.19× | 5/12 | 12/12 |
| find-url | 34.74 | 114.94 | 34.88 | 0.96× | 3.16× | 5/12 | 12/12 |
| find-title | 52.93 | 261.92 | 52.52 | 1.00× | 4.94× | 6/12 | 12/12 |
| Model nonempty | 0.96 | 4.86 | 1.03 | 0.98× | 4.57× | 5/12 | 12/12 |
| Title nonempty | 53.57 | 85.47 | 38.64 | 1.35× | 2.16× | 12/12 | 12/12 |
| URL nonempty | 23.43 | 45.97 | 10.34 | 2.18× | 4.34× | 12/12 | 12/12 |

[page47-b](page47-b.csv)

