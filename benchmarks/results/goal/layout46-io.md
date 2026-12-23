### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.83 | 251.9 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | keys-tier | 29.63 | 141.0 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | keys-peek | 27.87 | 132.6 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | keys-cache | 28.22 | 123.2 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | keys-fingerprint | 29.12 | 142.4 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | key-short | 28.89 | 145.1 | 0.00 | 0 | 0/14 |
| Q37 URL ranking | v45 | 28.92 | 132.0 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | DuckDB | 34.75 | 144.4 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | keys-tier | 13.34 | 61.2 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | keys-peek | 13.52 | 62.0 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | keys-cache | 13.78 | 61.8 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | keys-fingerprint | 13.48 | 61.4 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | key-short | 13.63 | 60.6 | 0.00 | 0 | 0/14 |
| Q38 Title ranking | v45 | 13.62 | 61.8 | 0.00 | 0 | 0/14 |
| composite-wide | DuckDB | 18.23 | 112.9 | 0.00 | 0 | 0/14 |
| composite-wide | keys-tier | 28.80 | 168.8 | 0.00 | 0 | 0/14 |
| composite-wide | keys-peek | 35.06 | 207.6 | 0.00 | 0 | 0/14 |
| composite-wide | keys-cache | 34.58 | 204.5 | 0.00 | 0 | 0/14 |
| composite-wide | keys-fingerprint | 33.97 | 193.4 | 0.00 | 0 | 0/14 |
| composite-wide | key-short | 28.43 | 164.9 | 0.00 | 0 | 0/14 |
| composite-wide | v45 | 28.31 | 165.3 | 0.00 | 0 | 0/14 |
| composite-hot | DuckDB | 7.51 | 38.8 | 0.00 | 0 | 0/14 |
| composite-hot | keys-tier | 5.70 | 38.3 | 0.00 | 0 | 0/14 |
| composite-hot | keys-peek | 5.31 | 35.9 | 0.00 | 0 | 0/14 |
| composite-hot | keys-cache | 5.94 | 40.1 | 0.00 | 0 | 0/14 |
| composite-hot | keys-fingerprint | 6.17 | 38.8 | 0.00 | 0 | 0/14 |
| composite-hot | key-short | 5.78 | 38.1 | 0.00 | 0 | 0/14 |
| composite-hot | v45 | 5.51 | 35.9 | 0.00 | 0 | 0/14 |
| composite-sparse | DuckDB | 6.70 | 32.9 | 0.00 | 0 | 0/14 |
| composite-sparse | keys-tier | 6.52 | 37.7 | 0.00 | 0 | 0/14 |
| composite-sparse | keys-peek | 6.39 | 35.8 | 0.00 | 0 | 0/14 |
| composite-sparse | keys-cache | 6.38 | 39.0 | 0.00 | 0 | 0/14 |
| composite-sparse | keys-fingerprint | 6.77 | 37.6 | 0.00 | 0 | 0/14 |
| composite-sparse | key-short | 6.55 | 34.7 | 0.00 | 0 | 0/14 |
| composite-sparse | v45 | 6.40 | 36.5 | 0.00 | 0 | 0/14 |
| composite-one | DuckDB | 18.84 | 111.6 | 0.00 | 0 | 0/14 |
| composite-one | keys-tier | 19.71 | 131.9 | 0.00 | 0 | 0/14 |
| composite-one | keys-peek | 18.94 | 126.2 | 0.00 | 0 | 0/14 |
| composite-one | keys-cache | 19.20 | 127.9 | 0.00 | 0 | 0/14 |
| composite-one | keys-fingerprint | 19.02 | 130.2 | 0.00 | 0 | 0/14 |
| composite-one | key-short | 20.05 | 131.5 | 0.00 | 0 | 0/14 |
| composite-one | v45 | 20.20 | 130.0 | 0.00 | 0 | 0/14 |
| distinct-wide | DuckDB | 18.77 | 116.8 | 0.00 | 0 | 0/14 |
| distinct-wide | keys-tier | 14.79 | 98.9 | 0.00 | 0 | 0/14 |
| distinct-wide | keys-peek | 16.03 | 103.9 | 0.00 | 0 | 0/14 |
| distinct-wide | keys-cache | 15.98 | 104.2 | 0.00 | 0 | 0/14 |
| distinct-wide | keys-fingerprint | 18.07 | 121.7 | 0.00 | 0 | 0/14 |
| distinct-wide | key-short | 15.81 | 101.2 | 0.00 | 0 | 0/14 |
| distinct-wide | v45 | 14.69 | 98.1 | 0.00 | 0 | 0/14 |
| self-spread-group | DuckDB | 19.62 | 117.7 | 0.00 | 0 | 0/14 |
| self-spread-group | keys-tier | 12.58 | 86.8 | 0.00 | 0 | 0/14 |
| self-spread-group | keys-peek | 11.85 | 80.7 | 0.00 | 0 | 0/14 |
| self-spread-group | keys-cache | 12.02 | 81.1 | 0.00 | 0 | 0/14 |
| self-spread-group | keys-fingerprint | 11.84 | 80.6 | 0.00 | 0 | 0/14 |
| self-spread-group | key-short | 12.21 | 78.7 | 0.00 | 0 | 0/14 |
| self-spread-group | v45 | 12.62 | 87.0 | 0.00 | 0 | 0/14 |
| self-many-exact | DuckDB | 36.75 | 251.1 | 0.00 | 0 | 0/14 |
| self-many-exact | keys-tier | 27.16 | 188.7 | 0.00 | 0 | 0/14 |
| self-many-exact | keys-peek | 26.56 | 185.6 | 0.00 | 0 | 0/14 |
| self-many-exact | keys-cache | 27.68 | 183.3 | 0.00 | 0 | 0/14 |
| self-many-exact | keys-fingerprint | 26.39 | 184.2 | 0.00 | 0 | 0/14 |
| self-many-exact | key-short | 25.72 | 176.2 | 0.00 | 0 | 0/14 |
| self-many-exact | v45 | 31.43 | 212.1 | 0.00 | 0 | 0/14 |
| self-dict-group | DuckDB | 7.13 | 34.0 | 0.00 | 0 | 0/14 |
| self-dict-group | keys-tier | 4.21 | 26.4 | 0.00 | 0 | 0/14 |
| self-dict-group | keys-peek | 4.35 | 27.4 | 0.00 | 0 | 0/14 |
| self-dict-group | keys-cache | 4.25 | 27.2 | 0.00 | 0 | 0/14 |
| self-dict-group | keys-fingerprint | 4.22 | 27.0 | 0.00 | 0 | 0/14 |
| self-dict-group | key-short | 4.84 | 31.3 | 0.00 | 0 | 0/14 |
| self-dict-group | v45 | 4.54 | 25.1 | 0.00 | 0 | 0/14 |
| self-many-group | DuckDB | 44.80 | 295.1 | 0.00 | 0 | 0/14 |
| self-many-group | keys-tier | 43.18 | 304.5 | 0.00 | 0 | 0/14 |
| self-many-group | keys-peek | 43.65 | 308.1 | 0.00 | 0 | 0/14 |
| self-many-group | keys-cache | 43.26 | 305.4 | 0.00 | 0 | 0/14 |
| self-many-group | keys-fingerprint | 46.07 | 316.4 | 0.00 | 0 | 0/14 |
| self-many-group | key-short | 38.54 | 248.0 | 0.00 | 0 | 0/14 |
| self-many-group | v45 | 47.84 | 313.5 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | DuckDB | 21.92 | 133.3 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | keys-tier | 15.93 | 109.5 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | keys-peek | 16.42 | 111.5 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | keys-cache | 15.60 | 105.8 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | keys-fingerprint | 15.84 | 107.5 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | key-short | 15.60 | 103.0 | 0.00 | 0 | 0/14 |
| spread-dense-NONE-group | v45 | 16.90 | 117.6 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | DuckDB | 18.41 | 110.9 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | keys-tier | 18.10 | 113.2 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | keys-peek | 17.83 | 113.6 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | keys-cache | 18.37 | 114.0 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | keys-fingerprint | 17.96 | 111.8 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | key-short | 18.77 | 117.6 | 0.00 | 0 | 0/14 |
| many-sparse-SNAPPY-group | v45 | 18.75 | 118.4 | 0.00 | 0 | 0/14 |
| report-Q14-8 | DuckDB | 76.53 | 515.8 | 0.00 | 0 | 1/14 |
| report-Q14-8 | keys-tier | 51.54 | 264.8 | 0.00 | 0 | 0/14 |
| report-Q14-8 | keys-peek | 52.36 | 274.7 | 0.00 | 0 | 0/14 |
| report-Q14-8 | keys-cache | 53.14 | 279.6 | 0.00 | 0 | 0/14 |
| report-Q14-8 | keys-fingerprint | 53.01 | 283.3 | 0.00 | 0 | 0/14 |
| report-Q14-8 | key-short | 51.78 | 275.7 | 0.00 | 0 | 0/14 |
| report-Q14-8 | v45 | 51.82 | 260.5 | 0.00 | 0 | 0/14 |
| report-Q15-8 | DuckDB | 63.71 | 409.0 | 0.00 | 0 | 0/14 |
| report-Q15-8 | keys-tier | 58.70 | 308.2 | 0.00 | 0 | 0/14 |
| report-Q15-8 | keys-peek | 57.59 | 301.2 | 0.00 | 0 | 0/14 |
| report-Q15-8 | keys-cache | 57.05 | 301.4 | 0.00 | 0 | 0/14 |
| report-Q15-8 | keys-fingerprint | 56.72 | 296.3 | 0.00 | 0 | 0/14 |
| report-Q15-8 | key-short | 56.68 | 296.8 | 0.00 | 0 | 0/14 |
| report-Q15-8 | v45 | 56.75 | 299.0 | 0.00 | 0 | 0/14 |
| top8 | DuckDB | 40.30 | 254.9 | 0.00 | 0 | 0/14 |
| top8 | keys-tier | 34.91 | 174.0 | 0.00 | 0 | 0/14 |
| top8 | keys-peek | 35.39 | 169.1 | 0.00 | 0 | 0/14 |
| top8 | keys-cache | 34.89 | 171.7 | 0.00 | 0 | 0/14 |
| top8 | keys-fingerprint | 34.95 | 168.3 | 0.00 | 0 | 0/14 |
| top8 | key-short | 34.83 | 166.2 | 0.00 | 0 | 0/14 |
| top8 | v45 | 35.29 | 171.8 | 0.00 | 0 | 0/14 |
| phrases8 | DuckDB | 36.89 | 233.7 | 0.00 | 0 | 0/14 |
| phrases8 | keys-tier | 31.25 | 159.5 | 0.00 | 0 | 0/14 |
| phrases8 | keys-peek | 30.84 | 159.3 | 0.00 | 0 | 0/14 |
| phrases8 | keys-cache | 30.68 | 158.3 | 0.00 | 0 | 0/14 |
| phrases8 | keys-fingerprint | 31.22 | 160.0 | 0.00 | 0 | 0/14 |
| phrases8 | key-short | 31.99 | 164.6 | 0.00 | 0 | 0/14 |
| phrases8 | v45 | 30.77 | 159.7 | 0.00 | 0 | 0/14 |

[layout46](layout46-stats.csv)
