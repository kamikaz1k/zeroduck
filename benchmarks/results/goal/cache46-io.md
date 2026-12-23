### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.50 | 223.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | keys-32 | 26.07 | 118.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | keys-cache | 25.88 | 117.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | keys-spare | 25.38 | 114.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | keys-small | 26.17 | 116.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 26.12 | 119.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.33 | 138.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | keys-32 | 12.78 | 58.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | keys-cache | 12.61 | 57.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | keys-spare | 13.07 | 58.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | keys-small | 13.63 | 61.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 12.84 | 56.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 492.95 | 3748.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | keys-32 | 300.85 | 2112.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | keys-cache | 311.82 | 2226.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | keys-spare | 287.06 | 2011.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | keys-small | 294.92 | 2053.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v45 | 296.40 | 2021.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 412.13 | 3176.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | keys-32 | 322.54 | 2123.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | keys-cache | 296.74 | 1947.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | keys-spare | 346.80 | 2253.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | keys-small | 309.92 | 1995.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 335.24 | 2179.9 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 22.16 | 142.7 | 0.00 | 0 | 0/12 |
| self-spread-group | keys-32 | 33.18 | 236.6 | 0.00 | 0 | 0/12 |
| self-spread-group | keys-cache | 13.66 | 95.4 | 0.00 | 0 | 0/12 |
| self-spread-group | keys-spare | 14.41 | 99.3 | 0.00 | 0 | 0/12 |
| self-spread-group | keys-small | 14.00 | 95.9 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 14.21 | 96.9 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.70 | 132.7 | 0.00 | 0 | 0/12 |
| self-hot-group | keys-32 | 15.10 | 107.0 | 0.00 | 0 | 0/12 |
| self-hot-group | keys-cache | 13.98 | 98.8 | 0.00 | 0 | 0/12 |
| self-hot-group | keys-spare | 14.38 | 100.7 | 0.00 | 0 | 0/12 |
| self-hot-group | keys-small | 14.44 | 100.2 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 14.42 | 100.2 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.11 | 31.5 | 0.00 | 0 | 0/12 |
| self-dict-group | keys-32 | 4.11 | 27.4 | 0.00 | 0 | 0/12 |
| self-dict-group | keys-cache | 4.10 | 26.5 | 0.00 | 0 | 0/12 |
| self-dict-group | keys-spare | 3.87 | 26.1 | 0.00 | 0 | 0/12 |
| self-dict-group | keys-small | 3.63 | 24.5 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.76 | 24.3 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 36.31 | 245.3 | 0.00 | 0 | 0/12 |
| self-many-exact | keys-32 | 25.91 | 181.3 | 0.00 | 0 | 0/12 |
| self-many-exact | keys-cache | 25.85 | 181.2 | 0.00 | 0 | 0/12 |
| self-many-exact | keys-spare | 26.87 | 188.3 | 0.00 | 0 | 0/12 |
| self-many-exact | keys-small | 31.05 | 214.5 | 0.00 | 0 | 0/12 |
| self-many-exact | v45 | 29.53 | 205.8 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 41.65 | 291.0 | 0.00 | 0 | 0/12 |
| self-many-group | keys-32 | 43.70 | 312.0 | 0.00 | 0 | 0/12 |
| self-many-group | keys-cache | 43.67 | 308.8 | 0.00 | 0 | 0/12 |
| self-many-group | keys-spare | 44.41 | 311.7 | 0.00 | 0 | 0/12 |
| self-many-group | keys-small | 44.45 | 288.5 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 44.63 | 299.1 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | DuckDB | 23.23 | 142.9 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | keys-32 | 39.07 | 284.4 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | keys-cache | 16.84 | 115.7 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | keys-spare | 17.21 | 120.6 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | keys-small | 17.65 | 120.9 | 0.00 | 0 | 0/12 |
| spread-dense-NONE-group | v45 | 17.82 | 124.8 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | DuckDB | 15.81 | 87.9 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | keys-32 | 11.62 | 73.5 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | keys-cache | 10.22 | 56.8 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | keys-spare | 9.58 | 56.7 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | keys-small | 9.08 | 58.3 | 0.00 | 0 | 0/12 |
| spread-sparse-SNAPPY-group | v45 | 9.46 | 60.1 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | DuckDB | 46.47 | 311.5 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | keys-32 | 72.29 | 497.3 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | keys-cache | 72.36 | 496.4 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | keys-spare | 73.49 | 505.9 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | keys-small | 73.16 | 507.7 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | v45 | 72.80 | 498.9 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | DuckDB | 18.18 | 113.3 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | keys-32 | 20.08 | 116.8 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | keys-cache | 18.54 | 114.8 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | keys-spare | 19.58 | 120.0 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | keys-small | 19.49 | 120.7 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | v45 | 20.49 | 120.5 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.58 | 38.9 | 0.00 | 0 | 0/12 |
| composite-hot | keys-32 | 6.02 | 39.1 | 0.00 | 0 | 0/12 |
| composite-hot | keys-cache | 5.73 | 38.0 | 0.00 | 0 | 0/12 |
| composite-hot | keys-spare | 6.02 | 39.7 | 0.00 | 0 | 0/12 |
| composite-hot | keys-small | 6.07 | 38.6 | 0.00 | 0 | 0/12 |
| composite-hot | v45 | 6.23 | 39.0 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.55 | 113.1 | 0.00 | 0 | 0/12 |
| composite-wide | keys-32 | 35.66 | 206.9 | 0.00 | 0 | 0/12 |
| composite-wide | keys-cache | 35.95 | 212.6 | 0.00 | 0 | 0/12 |
| composite-wide | keys-spare | 36.44 | 212.3 | 0.00 | 0 | 0/12 |
| composite-wide | keys-small | 30.74 | 180.9 | 0.00 | 0 | 0/12 |
| composite-wide | v45 | 29.01 | 165.9 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 17.73 | 110.1 | 0.00 | 0 | 0/12 |
| composite-one | keys-32 | 19.43 | 128.2 | 0.00 | 0 | 0/12 |
| composite-one | keys-cache | 19.27 | 129.4 | 0.00 | 0 | 0/12 |
| composite-one | keys-spare | 19.66 | 130.2 | 0.00 | 0 | 0/12 |
| composite-one | keys-small | 20.03 | 129.5 | 0.00 | 0 | 0/12 |
| composite-one | v45 | 20.04 | 130.3 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.87 | 27.7 | 0.00 | 0 | 0/12 |
| composite-sparse | keys-32 | 5.77 | 33.7 | 0.00 | 0 | 0/12 |
| composite-sparse | keys-cache | 5.73 | 33.2 | 0.00 | 0 | 0/12 |
| composite-sparse | keys-spare | 5.79 | 32.5 | 0.00 | 0 | 0/12 |
| composite-sparse | keys-small | 5.81 | 33.3 | 0.00 | 0 | 0/12 |
| composite-sparse | v45 | 5.83 | 33.1 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.12 | 112.3 | 0.00 | 0 | 0/12 |
| distinct-hot | keys-32 | 9.71 | 56.1 | 0.00 | 0 | 0/12 |
| distinct-hot | keys-cache | 9.53 | 54.9 | 0.00 | 0 | 0/12 |
| distinct-hot | keys-spare | 9.64 | 55.8 | 0.00 | 0 | 0/12 |
| distinct-hot | keys-small | 9.36 | 53.5 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 9.56 | 54.5 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.58 | 110.9 | 0.00 | 0 | 0/12 |
| distinct-wide | keys-32 | 15.03 | 95.9 | 0.00 | 0 | 0/12 |
| distinct-wide | keys-cache | 14.96 | 101.5 | 0.00 | 0 | 0/12 |
| distinct-wide | keys-spare | 14.81 | 97.7 | 0.00 | 0 | 0/12 |
| distinct-wide | keys-small | 13.47 | 89.1 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 14.07 | 93.8 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 42.73 | 257.4 | 0.00 | 0 | 0/12 |
| top8 | keys-32 | 34.96 | 166.1 | 0.00 | 0 | 0/12 |
| top8 | keys-cache | 35.71 | 169.1 | 0.00 | 0 | 0/12 |
| top8 | keys-spare | 34.97 | 172.6 | 0.00 | 0 | 0/12 |
| top8 | keys-small | 34.91 | 173.4 | 0.00 | 0 | 0/12 |
| top8 | v45 | 35.78 | 180.6 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.32 | 243.5 | 0.00 | 0 | 0/12 |
| phrases8 | keys-32 | 31.66 | 164.8 | 0.00 | 0 | 0/12 |
| phrases8 | keys-cache | 31.00 | 160.0 | 0.00 | 0 | 0/12 |
| phrases8 | keys-spare | 30.80 | 162.5 | 0.00 | 0 | 0/12 |
| phrases8 | keys-small | 30.82 | 159.1 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 31.43 | 160.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 155.58 | 1005.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | keys-32 | 129.53 | 737.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | keys-cache | 127.91 | 724.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | keys-spare | 137.78 | 761.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | keys-small | 126.07 | 721.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v45 | 136.99 | 830.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 197.19 | 1325.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | keys-32 | 161.09 | 1004.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | keys-cache | 142.37 | 870.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | keys-spare | 134.22 | 787.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | keys-small | 148.38 | 879.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v45 | 146.98 | 867.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 676.69 | 5129.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | keys-32 | 485.49 | 3312.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | keys-cache | 440.92 | 3028.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | keys-spare | 483.22 | 3387.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | keys-small | 470.74 | 3222.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v45 | 493.18 | 3452.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1034.73 | 7972.2 | 4.87 | 0 | 8/12 |
| report-Q14-100 | keys-32 | 481.29 | 3286.5 | 0.00 | 0 | 3/12 |
| report-Q14-100 | keys-cache | 456.15 | 3118.8 | 0.00 | 0 | 1/12 |
| report-Q14-100 | keys-spare | 562.66 | 3725.8 | 0.00 | 0 | 2/12 |
| report-Q14-100 | keys-small | 567.36 | 3928.1 | 0.00 | 0 | 2/12 |
| report-Q14-100 | v45 | 517.49 | 3595.8 | 0.00 | 0 | 1/12 |

[cache46](cache46-stats.csv)
