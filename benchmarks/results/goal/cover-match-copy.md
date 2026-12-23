### cover-match versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 273.36 | 421.03 | 284.99 | 0.94× | 1.52× | 4/10 | 9/10 |
| Q13 phrase ranking | 298.47 | 509.22 | 253.80 | 1.15× | 1.78× | 7/10 | 10/10 |
| report-Q14-100 | 447.48 | 991.97 | 423.00 | 1.07× | 2.49× | 6/10 | 10/10 |
| report-Q15-100 | 454.89 | 881.19 | 428.10 | 1.06× | 2.01× | 7/10 | 9/10 |
| Q37 URL ranking | 32.73 | 63.21 | 34.53 | 1.00× | 1.87× | 5/10 | 10/10 |
| Q38 Title ranking | 12.73 | 33.76 | 12.89 | 1.00× | 2.64× | 5/10 | 10/10 |
| phrases8 | 34.06 | 50.78 | 32.18 | 1.05× | 1.57× | 5/10 | 9/10 |
| top8 | 35.81 | 44.67 | 35.05 | 1.01× | 1.23× | 6/10 | 10/10 |
| report-Q14-8 | 49.91 | 82.70 | 50.78 | 1.01× | 1.59× | 6/10 | 10/10 |
| report-Q15-8 | 53.53 | 65.48 | 55.95 | 0.98× | 1.17× | 4/10 | 7/10 |
| self-spread-group | 13.64 | 20.59 | 14.82 | 0.99× | 1.42× | 5/10 | 10/10 |
| self-many-group | 47.91 | 42.53 | 46.56 | 1.01× | 0.93× | 6/10 | 4/10 |
| self-hot-group | 14.35 | 21.81 | 13.82 | 0.97× | 1.46× | 3/10 | 10/10 |
| self-many-exact | 30.41 | 40.36 | 27.84 | 1.01× | 1.38× | 5/10 | 10/10 |
| many-dense-SNAPPY-group | 85.41 | 56.47 | 74.19 | 1.10× | 0.69× | 8/10 | 0/10 |
| exact-Title-8 | 129.86 | 194.59 | 121.63 | 1.03× | 1.61× | 6/10 | 10/10 |
| exact-URL-8 | 131.59 | 190.85 | 112.13 | 1.05× | 1.45× | 7/10 | 9/10 |
| exact-Referer-8 | 117.28 | 158.30 | 130.12 | 0.99× | 1.29× | 5/10 | 8/10 |
| short-be3-group | 3.15 | 4.69 | 2.90 | 0.98× | 1.68× | 4/10 | 10/10 |
| short-be7-group | 2.60 | 4.29 | 2.65 | 0.96× | 1.55× | 2/10 | 10/10 |
| short-be16-group | 6.25 | 4.94 | 6.25 | 1.02× | 0.78× | 5/10 | 0/10 |
| short-variable-group | 6.33 | 5.88 | 5.78 | 0.96× | 1.01× | 4/10 | 6/10 |
| short-collisions-exact | 2.88 | 3.56 | 2.67 | 0.94× | 1.05× | 3/10 | 5/10 |
| mix-long | 16.35 | 19.09 | 17.53 | 0.94× | 1.16× | 1/10 | 6/10 |

[cover47-a](cover47-a.csv) · [cover47-b](cover47-b.csv)

