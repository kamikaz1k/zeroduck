### cover-copy versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 273.36 | 421.03 | 268.50 | 0.98× | 1.55× | 5/10 | 8/10 |
| Q13 phrase ranking | 298.47 | 509.22 | 276.08 | 1.04× | 1.66× | 6/10 | 9/10 |
| report-Q14-100 | 447.48 | 991.97 | 462.11 | 0.97× | 2.00× | 4/10 | 10/10 |
| report-Q15-100 | 454.89 | 881.19 | 458.76 | 0.95× | 1.74× | 5/10 | 10/10 |
| Q37 URL ranking | 32.73 | 63.21 | 31.63 | 1.04× | 2.08× | 7/10 | 10/10 |
| Q38 Title ranking | 12.73 | 33.76 | 12.62 | 1.02× | 2.64× | 7/10 | 10/10 |
| phrases8 | 34.06 | 50.78 | 31.03 | 1.10× | 1.53× | 7/10 | 10/10 |
| top8 | 35.81 | 44.67 | 33.03 | 1.01× | 1.25× | 6/10 | 9/10 |
| report-Q14-8 | 49.91 | 82.70 | 49.34 | 0.98× | 1.54× | 3/10 | 10/10 |
| report-Q15-8 | 53.53 | 65.48 | 52.98 | 1.02× | 1.27× | 6/10 | 9/10 |
| self-spread-group | 13.64 | 20.59 | 13.74 | 1.02× | 1.53× | 6/10 | 10/10 |
| self-many-group | 47.91 | 42.53 | 45.10 | 1.00× | 0.97× | 5/10 | 4/10 |
| self-hot-group | 14.35 | 21.81 | 13.90 | 1.00× | 1.50× | 5/10 | 10/10 |
| self-many-exact | 30.41 | 40.36 | 31.36 | 1.00× | 1.31× | 6/10 | 6/10 |
| many-dense-SNAPPY-group | 85.41 | 56.47 | 77.97 | 1.11× | 0.69× | 7/10 | 0/10 |
| exact-Title-8 | 129.86 | 194.59 | 137.35 | 0.93× | 1.37× | 4/10 | 10/10 |
| exact-URL-8 | 131.59 | 190.85 | 120.23 | 1.14× | 1.57× | 7/10 | 9/10 |
| exact-Referer-8 | 117.28 | 158.30 | 109.68 | 1.01× | 1.41× | 6/10 | 9/10 |
| short-be3-group | 3.15 | 4.69 | 2.69 | 1.08× | 1.74× | 8/10 | 10/10 |
| short-be7-group | 2.60 | 4.29 | 2.66 | 0.99× | 1.56× | 4/10 | 10/10 |
| short-be16-group | 6.25 | 4.94 | 5.97 | 1.07× | 0.78× | 7/10 | 1/10 |
| short-variable-group | 6.33 | 5.88 | 5.16 | 1.08× | 1.15× | 7/10 | 8/10 |
| short-collisions-exact | 2.88 | 3.56 | 2.76 | 0.99× | 1.09× | 4/10 | 6/10 |
| mix-long | 16.35 | 19.09 | 19.53 | 0.81× | 1.08× | 2/10 | 6/10 |

[cover47-a](cover47-a.csv) · [cover47-b](cover47-b.csv)

