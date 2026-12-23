# Protecting frequent keys before an exact top K

Each of the 18 original rankings of 64 groups agrees with DuckDB 2.0.1. These are offline space estimates. No speedup is inferred. [Raw results](length48.csv) · [Model](../../vm/rank_lengths.py) · [Tests](../../../tests/check_rank_lengths.py)

As in the [previous model](proof48.md), at most the first eligible PLAIN row in each 22-bit bucket can be omitted. Omit always drops that row. Page keeps it if another key at least 64 bytes long on the same page has the same length. Low8 uses only the bottom byte of the length. A collision keeps more keys. All future rows in the bucket are always kept. Equality uses every byte and the full measure.

All three variants check a stronger certificate than the original. A potentially affected group has a key long enough to be dropped and a bucket marked as having omitted a row. Keep the exact result only if there were no omissions or if the observed Kth count exceeds one and every affected count plus one is strictly below it. This proves all counts and all ties at the cutoff. Otherwise start over.

Each minimum and policy covers the same three samples, six columns, two scan directions and four limits. Changed counts attempts that dropped at least one row. Net savings deduct touched 4 KiB pages in a one-byte-per-bucket table and all rebuilt records on a retry. Retry volume counts compressed page data. Length collection, synchronization and inspecting the affected groups are free here.

| Minimum bytes | Policy | Changed | Retries | Net MiB | Retry MiB |
|---:|---|---:|---:|---:|---:|
| 64 | omit | 120 | 74 | -2,764.8 | 7,312.6 |
| 64 | page | 120 | 3 | +75.0 | 377.4 |
| 64 | low8 | 120 | 0 | -273.3 | 0.0 |
| 128 | omit | 120 | 34 | +1,842.7 | 3,297.6 |
| 128 | page | 120 | 2 | +456.0 | 256.0 |
| 128 | low8 | 120 | 0 | -251.8 | 0.0 |
| 256 | omit | 120 | 20 | +1,418.2 | 2,505.1 |
| 256 | page | 120 | 2 | +517.7 | 256.0 |
| 256 | low8 | 120 | 0 | -199.8 | 0.0 |
| 512 | omit | 120 | 0 | +3,362.7 | 0.0 |
| 512 | page | 120 | 0 | +944.3 | 0.0 |
| 512 | low8 | 112 | 0 | -197.7 | 0.0 |

## Mixed · shards 0, 50, 92, 99

Net MiB for K = 10, forward / reverse. An asterisk denotes a retry.

| Columns | Minimum | Omit | Page | Low8 |
|---|---:|---:|---:|---:|
| OriginalURL and SearchEngineID | 64 | -148.99\* / -148.36\* | +48.88 / +47.92 | +1.94 / +1.88 |
| OriginalURL and SearchEngineID | 128 | -151.70\* / -150.99\* | +48.97 / +48.16 | +1.94 / +1.89 |
| OriginalURL and SearchEngineID | 256 | +138.72 / +139.15 | +49.48 / +48.93 | +1.99 / +1.97 |
| OriginalURL and SearchEngineID | 512 | +112.69 / +113.15 | +47.86 / +47.50 | +1.68 / +1.67 |
| SearchPhrase and SearchEngineID | 64 | -21.50\* / -21.50\* | -3.87 / -3.87 | -3.88 / -3.88 |
| SearchPhrase and SearchEngineID | 128 | -26.55\* / -26.55\* | -3.84 / -3.84 | -3.86 / -3.86 |
| SearchPhrase and SearchEngineID | 256 | -0.41 / -0.41 | -0.41 / -0.41 | -0.42 / -0.42 |
| SearchPhrase and SearchEngineID | 512 | -0.04 / -0.04 | -0.04 / -0.04 | -0.04 / -0.04 |
| Title and OS | 64 | -51.93\* / -51.49\* | -2.66 / -2.64 | -3.57 / -3.56 |
| Title and OS | 128 | +17.14 / +17.36 | -2.65 / -2.63 | -3.57 / -3.56 |
| Title and OS | 256 | +1.66 / +1.68 | -2.83 / -2.83 | -3.75 / -3.75 |
| Title and OS | 512 | -2.19 / -2.19 | -2.29 / -2.29 | -2.45 / -2.45 |
| BrowserCountry and OS | 64 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 128 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 256 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 512 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| URL and SearchEngineID | 64 | +131.45 / +133.98 | +20.79 / +20.97 | -2.25 / -2.20 |
| URL and SearchEngineID | 128 | +106.91 / +108.00 | +22.15 / +22.19 | -2.17 / -2.15 |
| URL and SearchEngineID | 256 | +88.16 / +88.57 | +21.93 / +21.85 | -2.42 / -2.41 |
| URL and SearchEngineID | 512 | +72.16 / +72.52 | +17.43 / +17.37 | -2.94 / -2.93 |
| Referer and OS | 64 | -66.82\* / -65.62\* | +7.67 / +7.92 | -2.20 / -2.19 |
| Referer and OS | 128 | +50.97 / +51.12 | +8.41 / +8.46 | -2.12 / -2.11 |
| Referer and OS | 256 | +27.71 / +27.73 | +8.03 / +8.06 | -2.34 / -2.34 |
| Referer and OS | 512 | +7.95 / +7.96 | +3.26 / +3.27 | -3.26 / -3.26 |

## Last eight · shards 92, 93, 94, 95, 96, 97, 98, 99

Net MiB for K = 10, forward / reverse. An asterisk denotes a retry.

| Columns | Minimum | Omit | Page | Low8 |
|---|---:|---:|---:|---:|
| OriginalURL and SearchEngineID | 64 | -139.58\* / -139.16\* | +33.53 / +33.52 | +1.27 / +1.31 |
| OriginalURL and SearchEngineID | 128 | +194.84 / +195.19 | +33.83 / +33.83 | +1.29 / +1.33 |
| OriginalURL and SearchEngineID | 256 | +157.03 / +157.05 | +34.90 / +34.76 | +1.43 / +1.43 |
| OriginalURL and SearchEngineID | 512 | +114.73 / +114.88 | +33.11 / +33.01 | +1.03 / +1.04 |
| SearchPhrase and SearchEngineID | 64 | +7.29 / +7.29 | -3.71 / -3.71 | -3.76 / -3.76 |
| SearchPhrase and SearchEngineID | 128 | -2.13 / -2.13 | -3.71 / -3.71 | -3.77 / -3.77 |
| SearchPhrase and SearchEngineID | 256 | -1.10 / -1.10 | -1.12 / -1.12 | -1.17 / -1.17 |
| SearchPhrase and SearchEngineID | 512 | -0.11 / -0.11 | -0.11 / -0.11 | -0.12 / -0.12 |
| Title and OS | 64 | -97.62\* / -97.88\* | +0.26 / +0.21 | -2.87 / -2.87 |
| Title and OS | 128 | -125.45\* / -125.56\* | +0.44 / +0.42 | -2.84 / -2.84 |
| Title and OS | 256 | -167.80\* / -167.81\* | +0.11 / +0.11 | -3.24 / -3.24 |
| Title and OS | 512 | -2.50 / -2.50 | -2.71 / -2.71 | -3.42 / -3.42 |
| BrowserCountry and OS | 64 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 128 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 256 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 512 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| URL and SearchEngineID | 64 | +174.35 / +173.88 | +20.10 / +19.95 | -0.91 / -0.85 |
| URL and SearchEngineID | 128 | +135.81 / +135.79 | +22.29 / +22.14 | -0.67 / -0.66 |
| URL and SearchEngineID | 256 | +102.90 / +102.90 | +21.74 / +21.64 | -1.33 / -1.33 |
| URL and SearchEngineID | 512 | +89.00 / +89.07 | +17.29 / +17.25 | -2.14 / -2.14 |
| Referer and OS | 64 | +142.47 / +143.27 | +14.27 / +14.49 | -0.96 / -0.93 |
| Referer and OS | 128 | +90.92 / +91.06 | +16.10 / +16.10 | -0.71 / -0.69 |
| Referer and OS | 256 | +45.28 / +45.26 | +15.67 / +15.66 | -1.24 / -1.25 |
| Referer and OS | 512 | +12.37 / +12.37 | +7.06 / +7.07 | -3.02 / -3.01 |

## Separate · shards 15, 26, 37, 48

Net MiB for K = 10, forward / reverse. An asterisk denotes a retry.

| Columns | Minimum | Omit | Page | Low8 |
|---|---:|---:|---:|---:|
| OriginalURL and SearchEngineID | 64 | -3.16 / -3.16 | -3.57 / -3.57 | -3.76 / -3.76 |
| OriginalURL and SearchEngineID | 128 | -2.80 / -2.80 | -3.12 / -3.12 | -3.31 / -3.31 |
| OriginalURL and SearchEngineID | 256 | -2.11 / -2.11 | -2.32 / -2.32 | -2.50 / -2.50 |
| OriginalURL and SearchEngineID | 512 | -0.91 / -0.91 | -0.98 / -0.98 | -1.12 / -1.12 |
| SearchPhrase and SearchEngineID | 64 | -2.70 / -2.70 | -3.98 / -3.98 | -3.98 / -3.98 |
| SearchPhrase and SearchEngineID | 128 | -2.28 / -2.28 | -2.38 / -2.38 | -2.38 / -2.38 |
| SearchPhrase and SearchEngineID | 256 | -0.01 / -0.01 | -0.01 / -0.01 | -0.01 / -0.01 |
| SearchPhrase and SearchEngineID | 512 | -0.00 / -0.00 | -0.00 / -0.00 | -0.00 / -0.00 |
| Title and OS | 64 | -27.65\* / -27.62\* | -3.38 / -3.37 | -3.64 / -3.64 |
| Title and OS | 128 | -34.23\* / -34.23\* | -3.38 / -3.38 | -3.65 / -3.65 |
| Title and OS | 256 | -38.40\* / -38.40\* | -3.57 / -3.57 | -3.82 / -3.82 |
| Title and OS | 512 | -1.80 / -1.80 | -1.85 / -1.85 | -1.93 / -1.93 |
| BrowserCountry and OS | 64 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 128 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 256 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| BrowserCountry and OS | 512 | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 |
| URL and SearchEngineID | 64 | -49.71\* / -49.83\* | +3.59 / +3.55 | -2.72 / -2.72 |
| URL and SearchEngineID | 128 | +24.02 / +23.99 | +3.55 / +3.55 | -2.75 / -2.75 |
| URL and SearchEngineID | 256 | +20.98 / +20.97 | +3.05 / +3.05 | -2.95 / -2.95 |
| URL and SearchEngineID | 512 | +18.97 / +18.96 | +1.83 / +1.84 | -3.15 / -3.15 |
| Referer and OS | 64 | -41.47\* / -41.61\* | +1.95 / +1.99 | -2.94 / -2.94 |
| Referer and OS | 128 | +28.48 / +28.45 | +2.10 / +2.12 | -2.93 / -2.93 |
| Referer and OS | 256 | +11.49 / +11.49 | +1.81 / +1.81 | -3.18 / -3.18 |
| Referer and OS | 512 | -0.51 / -0.50 | -1.55 / -1.55 | -3.83 / -3.83 |
