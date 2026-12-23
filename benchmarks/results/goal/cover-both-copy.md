### cover-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 273.36 | 421.03 | 267.37 | 1.00× | 1.57× | 5/10 | 6/10 |
| Q13 phrase ranking | 298.47 | 509.22 | 298.17 | 1.00× | 1.49× | 5/10 | 10/10 |
| report-Q14-100 | 447.48 | 991.97 | 414.35 | 1.02× | 2.47× | 7/10 | 10/10 |
| report-Q15-100 | 454.89 | 881.19 | 416.72 | 1.11× | 1.89× | 6/10 | 10/10 |
| Q37 URL ranking | 32.73 | 63.21 | 32.44 | 1.00× | 2.09× | 5/10 | 10/10 |
| Q38 Title ranking | 12.73 | 33.76 | 12.86 | 0.99× | 2.61× | 5/10 | 10/10 |
| phrases8 | 34.06 | 50.78 | 33.86 | 1.00× | 1.45× | 5/10 | 9/10 |
| top8 | 35.81 | 44.67 | 35.90 | 0.99× | 1.28× | 5/10 | 9/10 |
| report-Q14-8 | 49.91 | 82.70 | 48.55 | 0.99× | 1.50× | 5/10 | 10/10 |
| report-Q15-8 | 53.53 | 65.48 | 54.42 | 0.98× | 1.17× | 4/10 | 8/10 |
| self-spread-group | 13.64 | 20.59 | 14.71 | 0.97× | 1.37× | 4/10 | 9/10 |
| self-many-group | 47.91 | 42.53 | 48.26 | 0.99× | 0.92× | 4/10 | 3/10 |
| self-hot-group | 14.35 | 21.81 | 13.81 | 0.97× | 1.50× | 4/10 | 10/10 |
| self-many-exact | 30.41 | 40.36 | 31.05 | 1.00× | 1.25× | 5/10 | 10/10 |
| many-dense-SNAPPY-group | 85.41 | 56.47 | 73.74 | 1.07× | 0.69× | 8/10 | 0/10 |
| exact-Title-8 | 129.86 | 194.59 | 144.72 | 0.92× | 1.36× | 2/10 | 9/10 |
| exact-URL-8 | 131.59 | 190.85 | 116.99 | 1.08× | 1.36× | 5/10 | 9/10 |
| exact-Referer-8 | 117.28 | 158.30 | 111.44 | 0.99× | 1.42× | 5/10 | 9/10 |
| short-be3-group | 3.15 | 4.69 | 2.95 | 1.07× | 1.72× | 6/10 | 10/10 |
| short-be7-group | 2.60 | 4.29 | 2.60 | 0.98× | 1.55× | 4/10 | 10/10 |
| short-be16-group | 6.25 | 4.94 | 6.09 | 1.06× | 0.78× | 7/10 | 1/10 |
| short-variable-group | 6.33 | 5.88 | 5.58 | 1.00× | 1.05× | 5/10 | 7/10 |
| short-collisions-exact | 2.88 | 3.56 | 2.72 | 0.99× | 1.09× | 5/10 | 8/10 |
| mix-long | 16.35 | 19.09 | 17.25 | 0.97× | 1.08× | 5/10 | 7/10 |

[cover47-a](cover47-a.csv) · [cover47-b](cover47-b.csv)

