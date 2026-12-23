### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 51.32 | 216.3 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | set-header | 25.71 | 119.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | set-bit | 26.32 | 122.1 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | span-int | 26.30 | 118.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 33.02 | 134.9 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | set-header | 12.57 | 56.6 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | set-bit | 12.84 | 56.8 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | span-int | 12.60 | 56.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 386.31 | 2971.8 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | set-header | 252.46 | 1812.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | set-bit | 252.34 | 1834.5 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | span-int | 270.35 | 1966.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 377.08 | 2886.0 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | set-header | 264.78 | 1912.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | set-bit | 252.19 | 1854.5 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | span-int | 255.02 | 1860.0 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 41.06 | 248.7 | 0.00 | 0 | 0/8 |
| phrases8 | set-header | 29.32 | 159.2 | 0.00 | 0 | 0/8 |
| phrases8 | set-bit | 29.13 | 164.7 | 0.00 | 0 | 0/8 |
| phrases8 | span-int | 29.93 | 166.8 | 0.00 | 0 | 0/8 |
| exact-Title-8 | DuckDB | 165.30 | 1116.0 | 0.00 | 0 | 0/8 |
| exact-Title-8 | set-header | 122.21 | 748.2 | 0.00 | 0 | 0/8 |
| exact-Title-8 | set-bit | 119.70 | 722.4 | 0.00 | 0 | 0/8 |
| exact-Title-8 | span-int | 121.61 | 759.0 | 0.00 | 0 | 0/8 |
| exact-URL-8 | DuckDB | 141.12 | 941.3 | 0.00 | 0 | 0/8 |
| exact-URL-8 | set-header | 115.66 | 671.6 | 0.00 | 0 | 0/8 |
| exact-URL-8 | set-bit | 116.19 | 688.3 | 0.00 | 0 | 0/8 |
| exact-URL-8 | span-int | 117.86 | 688.8 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | DuckDB | 149.76 | 1037.6 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | set-header | 118.78 | 681.3 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | set-bit | 117.47 | 682.7 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | span-int | 118.19 | 684.9 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | DuckDB | 5.74 | 24.3 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | set-header | 1.40 | 5.6 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | set-bit | 1.33 | 5.4 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | span-int | 1.38 | 5.5 | 0.00 | 0 | 0/8 |
| self-many-exact | DuckDB | 37.21 | 253.4 | 0.00 | 0 | 0/8 |
| self-many-exact | set-header | 30.37 | 210.5 | 0.00 | 0 | 0/8 |
| self-many-exact | set-bit | 30.84 | 219.9 | 0.00 | 0 | 0/8 |
| self-many-exact | span-int | 30.60 | 213.0 | 0.00 | 0 | 0/8 |
| self-spread-exact | DuckDB | 17.54 | 111.4 | 0.00 | 0 | 0/8 |
| self-spread-exact | set-header | 8.61 | 54.7 | 0.00 | 0 | 0/8 |
| self-spread-exact | set-bit | 9.14 | 58.5 | 0.00 | 0 | 0/8 |
| self-spread-exact | span-int | 8.87 | 54.1 | 0.00 | 0 | 0/8 |
| self-dict-exact | DuckDB | 4.68 | 24.9 | 0.00 | 0 | 0/8 |
| self-dict-exact | set-header | 2.13 | 12.3 | 0.00 | 0 | 0/8 |
| self-dict-exact | set-bit | 2.16 | 12.4 | 0.00 | 0 | 0/8 |
| self-dict-exact | span-int | 2.16 | 12.2 | 0.00 | 0 | 0/8 |
| self-hot-exact | DuckDB | 17.18 | 108.7 | 0.00 | 0 | 0/8 |
| self-hot-exact | set-header | 8.59 | 54.6 | 0.00 | 0 | 0/8 |
| self-hot-exact | set-bit | 9.17 | 58.7 | 0.00 | 0 | 0/8 |
| self-hot-exact | span-int | 8.61 | 54.3 | 0.00 | 0 | 0/8 |
| short-le3-exact | DuckDB | 3.45 | 14.4 | 0.00 | 0 | 0/8 |
| short-le3-exact | set-header | 1.53 | 7.5 | 0.00 | 0 | 0/8 |
| short-le3-exact | set-bit | 1.50 | 7.4 | 0.00 | 0 | 0/8 |
| short-le3-exact | span-int | 1.47 | 7.3 | 0.00 | 0 | 0/8 |
| short-be7-exact | DuckDB | 5.49 | 22.3 | 0.00 | 0 | 0/8 |
| short-be7-exact | set-header | 2.61 | 11.9 | 0.00 | 0 | 0/8 |
| short-be7-exact | set-bit | 2.90 | 11.9 | 0.00 | 0 | 0/8 |
| short-be7-exact | span-int | 2.51 | 12.3 | 0.00 | 0 | 0/8 |
| short-collisions-exact | DuckDB | 3.17 | 11.4 | 0.00 | 0 | 0/8 |
| short-collisions-exact | set-header | 2.53 | 15.6 | 0.00 | 0 | 0/8 |
| short-collisions-exact | set-bit | 2.90 | 17.8 | 0.00 | 0 | 0/8 |
| short-collisions-exact | span-int | 2.62 | 15.8 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 39.53 | 249.4 | 0.00 | 0 | 0/8 |
| top8 | set-header | 32.68 | 163.2 | 0.00 | 0 | 0/8 |
| top8 | set-bit | 32.53 | 164.9 | 0.00 | 0 | 0/8 |
| top8 | span-int | 32.28 | 157.0 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 87.26 | 602.6 | 0.00 | 0 | 1/8 |
| report-Q14-8 | set-header | 49.30 | 274.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | set-bit | 48.35 | 251.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 52.40 | 279.1 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 61.42 | 392.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | set-header | 54.04 | 275.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | set-bit | 52.90 | 285.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | span-int | 51.92 | 280.4 | 0.00 | 0 | 0/8 |

[header46-a](header46-a-stats.csv)
