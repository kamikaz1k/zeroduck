### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.46 | 248.1 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | set-bit | 30.57 | 148.6 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | set-header | 30.82 | 143.7 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | span-int | 28.19 | 132.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 32.97 | 137.9 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | set-bit | 13.16 | 58.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | set-header | 12.81 | 57.4 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | span-int | 12.48 | 55.9 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 375.35 | 2861.3 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | set-bit | 240.53 | 1721.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | set-header | 232.03 | 1693.4 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | span-int | 243.85 | 1749.7 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 383.49 | 2943.6 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | set-bit | 248.71 | 1811.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | set-header | 268.26 | 1944.0 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | span-int | 264.64 | 1937.9 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 58.35 | 376.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | set-bit | 52.47 | 267.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | set-header | 51.55 | 260.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | span-int | 51.90 | 269.5 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 73.21 | 492.3 | 0.00 | 0 | 1/8 |
| report-Q14-8 | set-bit | 51.02 | 260.2 | 0.00 | 0 | 0/8 |
| report-Q14-8 | set-header | 49.11 | 265.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 52.44 | 283.7 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 40.60 | 258.4 | 0.00 | 0 | 0/8 |
| top8 | set-bit | 33.38 | 161.4 | 0.00 | 0 | 0/8 |
| top8 | set-header | 32.39 | 159.3 | 0.00 | 0 | 0/8 |
| top8 | span-int | 32.36 | 157.7 | 0.00 | 0 | 0/8 |
| short-collisions-exact | DuckDB | 3.27 | 11.4 | 0.00 | 0 | 0/8 |
| short-collisions-exact | set-bit | 2.97 | 18.0 | 0.00 | 0 | 0/8 |
| short-collisions-exact | set-header | 2.57 | 15.5 | 0.00 | 0 | 0/8 |
| short-collisions-exact | span-int | 2.59 | 15.8 | 0.00 | 0 | 0/8 |
| short-be7-exact | DuckDB | 3.69 | 14.6 | 0.00 | 0 | 0/8 |
| short-be7-exact | set-bit | 1.62 | 8.3 | 0.00 | 0 | 0/8 |
| short-be7-exact | set-header | 1.61 | 8.1 | 0.00 | 0 | 0/8 |
| short-be7-exact | span-int | 1.61 | 8.1 | 0.00 | 0 | 0/8 |
| short-le3-exact | DuckDB | 3.73 | 14.7 | 0.00 | 0 | 0/8 |
| short-le3-exact | set-bit | 1.57 | 7.8 | 0.00 | 0 | 0/8 |
| short-le3-exact | set-header | 1.61 | 7.6 | 0.00 | 0 | 0/8 |
| short-le3-exact | span-int | 1.61 | 7.7 | 0.00 | 0 | 0/8 |
| self-hot-exact | DuckDB | 20.83 | 123.0 | 0.00 | 0 | 0/8 |
| self-hot-exact | set-bit | 11.17 | 69.4 | 0.00 | 0 | 0/8 |
| self-hot-exact | set-header | 11.10 | 66.0 | 0.00 | 0 | 0/8 |
| self-hot-exact | span-int | 10.03 | 64.0 | 0.00 | 0 | 0/8 |
| self-dict-exact | DuckDB | 5.22 | 26.1 | 0.00 | 0 | 0/8 |
| self-dict-exact | set-bit | 2.59 | 13.2 | 0.00 | 0 | 0/8 |
| self-dict-exact | set-header | 2.59 | 13.2 | 0.00 | 0 | 0/8 |
| self-dict-exact | span-int | 2.66 | 13.4 | 0.00 | 0 | 0/8 |
| self-spread-exact | DuckDB | 18.27 | 117.7 | 0.00 | 0 | 0/8 |
| self-spread-exact | set-bit | 9.16 | 58.9 | 0.00 | 0 | 0/8 |
| self-spread-exact | set-header | 8.91 | 54.3 | 0.00 | 0 | 0/8 |
| self-spread-exact | span-int | 8.57 | 54.4 | 0.00 | 0 | 0/8 |
| self-many-exact | DuckDB | 36.87 | 249.5 | 0.00 | 0 | 0/8 |
| self-many-exact | set-bit | 30.56 | 217.3 | 0.00 | 0 | 0/8 |
| self-many-exact | set-header | 29.27 | 206.3 | 0.00 | 0 | 0/8 |
| self-many-exact | span-int | 29.16 | 206.3 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | DuckDB | 5.48 | 23.9 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | set-bit | 1.28 | 5.6 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | set-header | 1.36 | 5.5 | 0.00 | 0 | 0/8 |
| exact-MobilePhoneModel-8 | span-int | 1.30 | 5.4 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | DuckDB | 154.34 | 1080.0 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | set-bit | 132.69 | 753.5 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | set-header | 137.82 | 800.3 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | span-int | 124.72 | 725.6 | 0.00 | 0 | 0/8 |
| exact-URL-8 | DuckDB | 136.64 | 949.1 | 0.00 | 0 | 0/8 |
| exact-URL-8 | set-bit | 112.52 | 675.1 | 0.00 | 0 | 0/8 |
| exact-URL-8 | set-header | 120.40 | 713.0 | 0.00 | 0 | 0/8 |
| exact-URL-8 | span-int | 115.00 | 682.5 | 0.00 | 0 | 0/8 |
| exact-Title-8 | DuckDB | 174.25 | 1197.5 | 0.00 | 0 | 0/8 |
| exact-Title-8 | set-bit | 119.25 | 726.3 | 0.00 | 0 | 0/8 |
| exact-Title-8 | set-header | 118.51 | 725.5 | 0.00 | 0 | 0/8 |
| exact-Title-8 | span-int | 123.50 | 768.6 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 38.27 | 243.3 | 0.00 | 0 | 0/8 |
| phrases8 | set-bit | 29.30 | 173.5 | 0.00 | 0 | 0/8 |
| phrases8 | set-header | 28.30 | 158.1 | 0.00 | 0 | 0/8 |
| phrases8 | span-int | 30.97 | 171.6 | 0.00 | 0 | 0/8 |

[header46-b](header46-b-stats.csv)
