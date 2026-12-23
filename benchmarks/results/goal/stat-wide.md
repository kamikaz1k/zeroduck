### stats-wide versus v38 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v38 | DuckDB | Candidate | vs v38 | vs DuckDB | Wins vs v38 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| range-URL-lt-https:// | 32.08 | 93.72 | 23.98 | 1.40× | 3.73× | 8/9 | 9/9 |
| range-URL-gt-https://www. | 31.49 | 30.48 | 3.46 | 9.25× | 8.72× | 9/9 | 9/9 |
| range-URL-eq-unknown | 32.77 | 3.70 | 3.02 | 10.40× | 1.20× | 9/9 | 7/9 |
| range-Title-gt-Яндекс | 49.20 | 240.82 | 49.42 | 1.00× | 4.70× | 4/9 | 9/9 |
| range-Title-le-z | 52.29 | 261.48 | 50.83 | 1.03× | 5.21× | 5/9 | 9/9 |
| range-Title-ge-Я | 49.04 | 256.00 | 48.52 | 1.00× | 4.91× | 6/9 | 9/9 |
| range-SearchPhrase-ne-газета | 14.42 | 31.67 | 14.54 | 0.99× | 2.17× | 3/9 | 9/9 |
| range-SearchPhrase-eq-google | 14.66 | 31.85 | 14.01 | 1.04× | 2.27× | 7/9 | 9/9 |
| range-Referer-ge-https:// | 38.54 | 100.99 | 38.65 | 1.00× | 2.57× | 5/9 | 9/9 |
| range-Referer-lt-a | 36.37 | 97.65 | 36.38 | 0.99× | 2.60× | 2/9 | 9/9 |
| range-MobilePhoneModel-gt-Nokia | 1.37 | 5.70 | 1.34 | 1.02× | 4.58× | 6/9 | 9/9 |
| range-URL-starts_with-http | 32.13 | 81.43 | 11.09 | 2.90× | 7.37× | 9/9 | 9/9 |
| range-Title-starts_with-Моск | 50.79 | 241.37 | 54.23 | 1.00× | 4.67× | 3/9 | 9/9 |
| range-URL-ge- | 29.28 | 76.66 | 2.91 | 9.95× | 26.91× | 9/9 | 9/9 |
| range-URL-starts_with-https:// | 36.44 | 79.50 | 27.55 | 1.34× | 2.98× | 8/9 | 9/9 |
| range-Referer-starts_with-https:// | 40.39 | 107.14 | 41.32 | 1.00× | 2.44× | 5/9 | 9/9 |
| range-URL-starts_with-z | 30.38 | 3.47 | 2.78 | 10.88× | 1.26× | 9/9 | 9/9 |
| URL nonempty | 27.01 | 45.64 | 10.21 | 2.66× | 4.43× | 9/9 | 9/9 |
| Title nonempty | 44.60 | 78.77 | 36.70 | 1.24× | 2.16× | 9/9 | 9/9 |
| Model nonempty | 0.91 | 3.49 | 0.92 | 0.98× | 3.85× | 4/9 | 9/9 |
| urlraw100 | 307.27 | 792.43 | 105.44 | 2.60× | 7.61× | 9/9 | 9/9 |
| titleraw100 | 379.96 | 1901.79 | 278.38 | 1.32× | 7.01× | 7/9 | 9/9 |

[stat-wide](stat-wide.csv)

