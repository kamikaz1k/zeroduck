### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | DuckDB | 393.81 | 3011.0 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | keys-tier | 275.60 | 1937.4 | 0.00 | 0 | 2/10 |
| Q6 distinct phrases | key-short | 261.96 | 1871.2 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | empty-runs | 251.58 | 1786.8 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | v45 | 256.83 | 1828.5 | 0.00 | 0 | 2/10 |
| Q13 phrase ranking | DuckDB | 391.35 | 2997.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | keys-tier | 340.45 | 2276.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | key-short | 299.99 | 1973.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | empty-runs | 300.46 | 1951.2 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | v45 | 288.09 | 1878.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 817.69 | 6325.6 | 1.74 | 0 | 8/10 |
| report-Q14-100 | keys-tier | 576.39 | 3885.8 | 0.00 | 0 | 2/10 |
| report-Q14-100 | key-short | 532.43 | 3676.6 | 0.00 | 0 | 1/10 |
| report-Q14-100 | empty-runs | 492.50 | 3367.2 | 0.00 | 0 | 4/10 |
| report-Q14-100 | v45 | 479.12 | 3274.8 | 0.00 | 0.5 | 5/10 |
| report-Q15-100 | DuckDB | 578.89 | 4437.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | keys-tier | 436.96 | 2960.4 | 0.00 | 0 | 1/10 |
| report-Q15-100 | key-short | 449.89 | 3099.3 | 0.00 | 0 | 2/10 |
| report-Q15-100 | empty-runs | 472.36 | 3215.6 | 0.00 | 0 | 2/10 |
| report-Q15-100 | v45 | 478.36 | 3318.6 | 0.00 | 0 | 1/10 |
| composite-one | DuckDB | 17.47 | 108.7 | 0.00 | 0 | 0/10 |
| composite-one | keys-tier | 20.02 | 134.4 | 0.00 | 0 | 0/10 |
| composite-one | key-short | 20.89 | 134.2 | 0.00 | 0 | 0/10 |
| composite-one | empty-runs | 20.52 | 131.6 | 0.00 | 0 | 0/10 |
| composite-one | v45 | 21.20 | 132.6 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 18.67 | 116.5 | 0.00 | 0 | 0/10 |
| composite-wide | keys-tier | 30.15 | 174.7 | 0.00 | 0 | 0/10 |
| composite-wide | key-short | 31.69 | 180.9 | 0.00 | 0 | 0/10 |
| composite-wide | empty-runs | 31.74 | 181.4 | 0.00 | 0 | 0/10 |
| composite-wide | v45 | 30.71 | 176.0 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 5.91 | 30.1 | 0.00 | 0 | 0/10 |
| composite-sparse | keys-tier | 6.24 | 34.9 | 0.00 | 0 | 0/10 |
| composite-sparse | key-short | 5.94 | 33.8 | 0.00 | 0 | 0/10 |
| composite-sparse | empty-runs | 6.04 | 33.5 | 0.00 | 0 | 0/10 |
| composite-sparse | v45 | 6.22 | 35.0 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.83 | 39.1 | 0.00 | 0 | 0/10 |
| composite-hot | keys-tier | 5.84 | 38.3 | 0.00 | 0 | 0/10 |
| composite-hot | key-short | 5.46 | 37.0 | 0.00 | 0 | 0/10 |
| composite-hot | empty-runs | 6.04 | 39.6 | 0.00 | 0 | 0/10 |
| composite-hot | v45 | 5.60 | 37.7 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 26.95 | 180.5 | 0.00 | 0 | 0/10 |
| distinct-one | keys-tier | 23.10 | 149.4 | 0.00 | 0 | 0/10 |
| distinct-one | key-short | 23.19 | 143.0 | 0.00 | 0 | 0/10 |
| distinct-one | empty-runs | 22.50 | 142.9 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 22.57 | 142.7 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 17.29 | 110.7 | 0.00 | 0 | 0/10 |
| distinct-hot | keys-tier | 10.08 | 55.1 | 0.00 | 0 | 0/10 |
| distinct-hot | key-short | 9.99 | 55.9 | 0.00 | 0 | 0/10 |
| distinct-hot | empty-runs | 9.54 | 55.2 | 0.00 | 0 | 0/10 |
| distinct-hot | v45 | 9.78 | 53.9 | 0.00 | 0 | 0/10 |
| self-dict-exact | DuckDB | 5.66 | 26.0 | 0.00 | 0 | 0/10 |
| self-dict-exact | keys-tier | 2.16 | 12.8 | 0.00 | 0 | 0/10 |
| self-dict-exact | key-short | 3.12 | 17.5 | 0.00 | 0 | 0/10 |
| self-dict-exact | empty-runs | 2.32 | 13.2 | 0.00 | 0 | 0/10 |
| self-dict-exact | v45 | 2.28 | 12.5 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 6.07 | 30.1 | 0.00 | 0 | 0/10 |
| self-dict-group | keys-tier | 3.58 | 24.3 | 0.00 | 0 | 0/10 |
| self-dict-group | key-short | 4.40 | 28.4 | 0.00 | 0 | 0/10 |
| self-dict-group | empty-runs | 3.72 | 24.0 | 0.00 | 0 | 0/10 |
| self-dict-group | v45 | 3.68 | 24.8 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 20.57 | 132.3 | 0.00 | 0 | 0/10 |
| self-hot-group | keys-tier | 14.44 | 94.0 | 0.00 | 0 | 0/10 |
| self-hot-group | key-short | 13.92 | 97.9 | 0.00 | 0 | 0/10 |
| self-hot-group | empty-runs | 14.58 | 101.1 | 0.00 | 0 | 0/10 |
| self-hot-group | v45 | 14.34 | 100.9 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 36.07 | 245.9 | 0.00 | 0 | 0/10 |
| self-many-exact | keys-tier | 30.45 | 193.8 | 0.00 | 0 | 0/10 |
| self-many-exact | key-short | 26.73 | 184.1 | 0.00 | 0 | 0/10 |
| self-many-exact | empty-runs | 31.97 | 219.3 | 0.00 | 0 | 0/10 |
| self-many-exact | v45 | 31.13 | 215.3 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 41.93 | 288.3 | 0.00 | 0 | 0/10 |
| self-many-group | keys-tier | 45.08 | 308.1 | 0.00 | 0 | 0/10 |
| self-many-group | key-short | 38.69 | 256.0 | 0.00 | 0 | 0/10 |
| self-many-group | empty-runs | 43.05 | 294.4 | 0.00 | 0 | 0/10 |
| self-many-group | v45 | 42.34 | 290.9 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 17.47 | 113.8 | 0.00 | 0 | 0/10 |
| self-spread-group | keys-tier | 12.45 | 85.4 | 0.00 | 0 | 0/10 |
| self-spread-group | key-short | 11.42 | 76.3 | 0.00 | 0 | 0/10 |
| self-spread-group | empty-runs | 12.70 | 87.3 | 0.00 | 0 | 0/10 |
| self-spread-group | v45 | 12.45 | 86.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 140.30 | 965.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | keys-tier | 123.54 | 700.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | key-short | 120.47 | 693.7 | 0.00 | 0 | 0/10 |
| exact-URL-8 | empty-runs | 125.47 | 721.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | v45 | 128.35 | 715.4 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 167.07 | 1134.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | keys-tier | 129.00 | 761.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | key-short | 131.15 | 760.4 | 0.00 | 0 | 0/10 |
| exact-Title-8 | empty-runs | 132.10 | 781.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | v45 | 134.31 | 773.7 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | DuckDB | 160.11 | 1097.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | keys-tier | 136.59 | 774.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | key-short | 133.86 | 786.1 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | empty-runs | 149.23 | 834.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | v45 | 153.03 | 894.9 | 0.00 | 0 | 2/10 |
| phrases8 | DuckDB | 46.08 | 291.8 | 0.00 | 0 | 0/10 |
| phrases8 | keys-tier | 35.79 | 214.1 | 0.00 | 0 | 0/10 |
| phrases8 | key-short | 33.69 | 175.3 | 0.00 | 0 | 0/10 |
| phrases8 | empty-runs | 32.11 | 169.0 | 0.00 | 0 | 0/10 |
| phrases8 | v45 | 32.49 | 174.4 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 40.55 | 256.2 | 0.00 | 0 | 0/10 |
| top8 | keys-tier | 35.64 | 171.6 | 0.00 | 0 | 0/10 |
| top8 | key-short | 36.23 | 175.2 | 0.00 | 0 | 0/10 |
| top8 | empty-runs | 36.99 | 174.0 | 0.00 | 0 | 0/10 |
| top8 | v45 | 36.71 | 180.3 | 0.00 | 0 | 0/10 |
| report-Q11-100 | DuckDB | 153.03 | 1096.5 | 0.00 | 0 | 0/10 |
| report-Q11-100 | keys-tier | 68.39 | 492.2 | 0.00 | 0 | 0/10 |
| report-Q11-100 | key-short | 67.22 | 495.1 | 0.00 | 0 | 0/10 |
| report-Q11-100 | empty-runs | 70.65 | 524.5 | 0.00 | 0 | 0/10 |
| report-Q11-100 | v45 | 66.15 | 477.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 82.31 | 560.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | keys-tier | 56.24 | 299.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | key-short | 53.93 | 289.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | empty-runs | 54.20 | 278.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 53.20 | 281.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 59.68 | 380.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | keys-tier | 56.29 | 278.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | key-short | 55.03 | 275.6 | 0.00 | 0 | 0/10 |
| report-Q15-8 | empty-runs | 55.61 | 292.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | v45 | 54.98 | 282.2 | 0.00 | 0 | 0/10 |

[short46](short46-stats.csv)
