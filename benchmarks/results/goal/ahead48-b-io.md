### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.49 | 121.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 58.22 | 223.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | ahead-two | 26.84 | 124.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | ahead-next | 26.42 | 120.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.61 | 62.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 38.11 | 158.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | ahead-two | 13.01 | 58.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | ahead-next | 12.77 | 58.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 260.88 | 1896.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 442.25 | 3369.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | ahead-two | 225.52 | 1629.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | ahead-next | 241.89 | 1725.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 300.17 | 2107.3 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 484.46 | 3705.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | ahead-two | 300.85 | 2135.5 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | ahead-next | 272.77 | 1932.0 | 0.00 | 0 | 0/12 |
| large-27-exact | v47 | 876.12 | 6615.6 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 352.08 | 2728.6 | 0.00 | 0 | 0/12 |
| large-27-exact | ahead-two | 700.62 | 5230.9 | 0.00 | 0 | 0/12 |
| large-27-exact | ahead-next | 713.00 | 5332.5 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 396.26 | 2848.8 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 269.20 | 2081.0 | 0.00 | 0 | 0/12 |
| large-17-group | ahead-two | 296.51 | 2164.4 | 0.00 | 0 | 0/12 |
| large-17-group | ahead-next | 377.03 | 2746.1 | 0.00 | 0 | 0/12 |
| large-8-exact | v47 | 132.66 | 910.4 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 79.32 | 598.3 | 0.00 | 0 | 0/12 |
| large-8-exact | ahead-two | 105.51 | 711.3 | 0.00 | 0 | 0/12 |
| large-8-exact | ahead-next | 109.70 | 748.5 | 0.00 | 0 | 0/12 |
| large-4-exact | v47 | 60.88 | 389.9 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 43.88 | 309.5 | 0.00 | 0 | 0/12 |
| large-4-exact | ahead-two | 62.25 | 409.0 | 0.00 | 0 | 0/12 |
| large-4-exact | ahead-next | 63.45 | 420.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 3.54 | 17.7 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.80 | 13.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | ahead-two | 3.33 | 16.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | ahead-next | 3.05 | 16.6 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 12.21 | 82.0 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.00 | 117.5 | 0.00 | 0 | 0/12 |
| self-spread-group | ahead-two | 12.65 | 86.9 | 0.00 | 0 | 0/12 |
| self-spread-group | ahead-next | 12.48 | 84.6 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 50.01 | 347.8 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 47.30 | 329.4 | 0.00 | 0 | 0/12 |
| self-many-group | ahead-two | 47.94 | 320.5 | 0.00 | 0 | 0/12 |
| self-many-group | ahead-next | 50.24 | 341.1 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 13.43 | 94.1 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.56 | 121.8 | 0.00 | 0 | 0/12 |
| self-hot-group | ahead-two | 13.79 | 96.6 | 0.00 | 0 | 0/12 |
| self-hot-group | ahead-next | 13.97 | 98.5 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 33.38 | 227.7 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 41.11 | 279.3 | 0.00 | 0 | 0/12 |
| self-many-exact | ahead-two | 31.66 | 217.5 | 0.00 | 0 | 0/12 |
| self-many-exact | ahead-next | 33.56 | 234.2 | 0.00 | 0 | 0/12 |
| short-be3-exact | v47 | 1.67 | 8.2 | 0.00 | 0 | 0/12 |
| short-be3-exact | DuckDB | 3.54 | 14.6 | 0.00 | 0 | 0/12 |
| short-be3-exact | ahead-two | 1.63 | 8.3 | 0.00 | 0 | 0/12 |
| short-be3-exact | ahead-next | 1.64 | 8.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 112.52 | 651.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 155.64 | 1064.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | ahead-two | 111.10 | 707.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | ahead-next | 109.64 | 662.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 108.76 | 680.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 158.11 | 1082.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | ahead-two | 119.24 | 700.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | ahead-next | 119.32 | 735.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 118.51 | 732.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 169.86 | 1144.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | ahead-two | 134.65 | 808.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | ahead-next | 121.83 | 766.3 | 0.00 | 0 | 0/12 |
| top8 | v47 | 32.79 | 160.0 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 45.42 | 275.2 | 0.00 | 0 | 0/12 |
| top8 | ahead-two | 35.41 | 185.1 | 0.00 | 0 | 0/12 |
| top8 | ahead-next | 33.52 | 164.2 | 0.00 | 0 | 0/12 |
| phrases8 | v47 | 29.72 | 157.6 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 40.93 | 257.6 | 0.00 | 0 | 0/12 |
| phrases8 | ahead-two | 32.81 | 180.9 | 0.00 | 0 | 0/12 |
| phrases8 | ahead-next | 29.54 | 159.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 358.09 | 2660.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 677.06 | 5210.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | ahead-two | 386.72 | 2819.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | ahead-next | 346.78 | 2546.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 445.32 | 3234.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1046.80 | 8022.9 | 61.78 | 0 | 11/12 |
| report-Q14-100 | ahead-two | 457.66 | 3326.1 | 0.00 | 0 | 1/12 |
| report-Q14-100 | ahead-next | 446.05 | 3250.6 | 0.00 | 0 | 1/12 |

[ahead48-b](ahead48-b-stats.csv)
