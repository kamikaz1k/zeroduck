### stats-range versus v38 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v38 | DuckDB | Candidate | vs v38 | vs DuckDB | Wins vs v38 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| range-URL-lt-https:// | 31.30 | 82.41 | 25.11 | 1.25× | 3.26× | 6/6 | 6/6 |
| range-URL-gt-https://www. | 31.75 | 30.84 | 3.47 | 9.34× | 8.83× | 6/6 | 6/6 |
| range-URL-eq-unknown | 29.56 | 3.39 | 2.75 | 10.77× | 1.25× | 6/6 | 6/6 |
| range-Title-gt-Яндекс | 49.24 | 245.07 | 50.31 | 0.99× | 4.69× | 3/6 | 6/6 |
| range-Title-le-z | 47.11 | 248.46 | 47.78 | 1.00× | 5.01× | 2/6 | 6/6 |
| range-Title-ge-Я | 52.51 | 241.44 | 51.74 | 1.04× | 4.79× | 4/6 | 6/6 |
| range-SearchPhrase-ne-газета | 14.71 | 33.24 | 14.71 | 1.00× | 2.25× | 3/6 | 6/6 |
| range-SearchPhrase-eq-google | 13.89 | 29.24 | 14.03 | 0.99× | 2.07× | 3/6 | 6/6 |
| range-Referer-ge-https:// | 46.06 | 116.60 | 39.66 | 1.05× | 2.64× | 3/6 | 6/6 |
| range-Referer-lt-a | 40.06 | 90.70 | 36.49 | 1.10× | 2.49× | 5/6 | 6/6 |
| range-MobilePhoneModel-gt-Nokia | 1.24 | 5.40 | 1.28 | 0.98× | 4.21× | 1/6 | 6/6 |
| range-URL-starts_with-http | 33.43 | 87.68 | 38.59 | 1.00× | 2.35× | 2/6 | 6/6 |
| range-Title-starts_with-Моск | 54.52 | 256.59 | 63.90 | 0.98× | 4.33× | 3/6 | 6/6 |

[stat-hold](stat-hold.csv)

