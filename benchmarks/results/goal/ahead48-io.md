### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.96 | 122.3 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 57.08 | 223.4 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | ahead-next | 26.25 | 120.1 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | ahead-two | 27.19 | 122.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.54 | 60.2 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 37.53 | 155.5 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | ahead-next | 12.87 | 58.6 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | ahead-two | 13.14 | 58.9 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 264.19 | 1896.4 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 442.25 | 3369.4 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | ahead-next | 249.39 | 1808.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | ahead-two | 247.78 | 1759.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 308.98 | 2244.5 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | DuckDB | 522.08 | 3940.8 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | ahead-next | 283.60 | 2049.3 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | ahead-two | 319.86 | 2299.6 | 0.00 | 0 | 1/24 |
| report-Q14-100 | v47 | 445.32 | 3234.9 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 1046.80 | 8022.9 | 50.23 | 0 | 21/24 |
| report-Q14-100 | ahead-next | 436.59 | 3136.6 | 0.00 | 0 | 1/24 |
| report-Q14-100 | ahead-two | 416.89 | 2955.3 | 0.00 | 0 | 1/24 |
| report-Q15-100 | v47 | 400.33 | 2943.9 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 699.90 | 5330.7 | 0.00 | 0 | 0/24 |
| report-Q15-100 | ahead-next | 363.32 | 2690.4 | 0.00 | 0 | 0/24 |
| report-Q15-100 | ahead-two | 386.72 | 2819.8 | 0.00 | 0 | 0/24 |
| phrases8 | v47 | 29.31 | 154.1 | 0.00 | 0 | 0/24 |
| phrases8 | DuckDB | 38.70 | 241.4 | 0.00 | 0 | 0/24 |
| phrases8 | ahead-next | 29.06 | 154.2 | 0.00 | 0 | 0/24 |
| phrases8 | ahead-two | 32.87 | 180.9 | 0.00 | 0 | 0/24 |
| top8 | v47 | 32.88 | 160.3 | 0.00 | 0 | 0/24 |
| top8 | DuckDB | 43.40 | 263.3 | 0.00 | 0 | 0/24 |
| top8 | ahead-next | 33.86 | 165.7 | 0.00 | 0 | 0/24 |
| top8 | ahead-two | 37.00 | 192.5 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v47 | 126.46 | 786.7 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 176.03 | 1179.9 | 0.00 | 0 | 0/24 |
| exact-Title-8 | ahead-next | 125.09 | 774.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | ahead-two | 128.18 | 782.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 117.64 | 724.3 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 164.51 | 1132.3 | 0.00 | 0 | 0/24 |
| exact-URL-8 | ahead-next | 121.99 | 747.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | ahead-two | 125.97 | 704.5 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v47 | 112.34 | 665.3 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | DuckDB | 163.81 | 1112.4 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | ahead-next | 110.04 | 671.8 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | ahead-two | 111.44 | 707.9 | 0.00 | 0 | 0/24 |
| short-be3-exact | v47 | 1.96 | 8.6 | 0.00 | 0 | 0/24 |
| short-be3-exact | DuckDB | 4.05 | 15.7 | 0.00 | 0 | 0/24 |
| short-be3-exact | ahead-next | 2.07 | 9.6 | 0.00 | 0 | 0/24 |
| short-be3-exact | ahead-two | 2.00 | 8.7 | 0.00 | 0 | 0/24 |
| self-many-exact | v47 | 34.28 | 236.8 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 41.31 | 283.4 | 0.00 | 0 | 0/24 |
| self-many-exact | ahead-next | 31.65 | 217.2 | 0.00 | 0 | 0/24 |
| self-many-exact | ahead-two | 31.66 | 218.1 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 13.66 | 95.4 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.29 | 126.8 | 0.00 | 0 | 0/24 |
| self-hot-group | ahead-next | 14.45 | 100.6 | 0.00 | 0 | 0/24 |
| self-hot-group | ahead-two | 14.23 | 97.8 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 54.03 | 370.2 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 52.02 | 351.9 | 0.00 | 0 | 0/24 |
| self-many-group | ahead-next | 52.81 | 350.7 | 0.00 | 0 | 0/24 |
| self-many-group | ahead-two | 49.92 | 345.4 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 12.22 | 82.6 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 19.54 | 118.5 | 0.00 | 0 | 0/24 |
| self-spread-group | ahead-next | 12.81 | 87.4 | 0.00 | 0 | 0/24 |
| self-spread-group | ahead-two | 12.73 | 87.6 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v47 | 3.56 | 17.4 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.71 | 12.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | ahead-next | 3.10 | 16.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | ahead-two | 3.49 | 16.4 | 0.00 | 0 | 0/24 |
| large-4-exact | v47 | 60.88 | 396.5 | 0.00 | 0 | 0/24 |
| large-4-exact | DuckDB | 52.79 | 358.2 | 0.00 | 0 | 0/24 |
| large-4-exact | ahead-next | 64.93 | 420.2 | 0.00 | 0 | 0/24 |
| large-4-exact | ahead-two | 63.90 | 413.9 | 0.00 | 0 | 0/24 |
| large-8-exact | v47 | 132.66 | 905.1 | 0.00 | 0 | 0/24 |
| large-8-exact | DuckDB | 79.32 | 598.3 | 0.00 | 0 | 0/24 |
| large-8-exact | ahead-next | 119.80 | 810.0 | 0.00 | 0 | 0/24 |
| large-8-exact | ahead-two | 106.47 | 713.1 | 0.00 | 0 | 0/24 |
| large-17-group | v47 | 403.86 | 2888.3 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 247.81 | 1920.0 | 0.00 | 0 | 0/24 |
| large-17-group | ahead-next | 377.11 | 2766.7 | 0.00 | 0 | 0/24 |
| large-17-group | ahead-two | 313.21 | 2265.2 | 0.00 | 0 | 0/24 |
| large-27-exact | v47 | 821.04 | 6209.9 | 0.00 | 0 | 0/24 |
| large-27-exact | DuckDB | 333.50 | 2575.5 | 0.00 | 0 | 0/24 |
| large-27-exact | ahead-next | 723.92 | 5395.6 | 0.00 | 0 | 0/24 |
| large-27-exact | ahead-two | 713.34 | 5346.0 | 0.00 | 0 | 0/24 |

[ahead48-a](ahead48-a-stats.csv) · [ahead48-b](ahead48-b-stats.csv)
