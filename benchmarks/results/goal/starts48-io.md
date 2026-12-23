### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.50 | 121.0 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 56.05 | 217.7 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | start-one | 31.67 | 143.4 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | start-two | 27.03 | 121.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.45 | 61.3 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 35.48 | 150.0 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | start-one | 14.31 | 64.6 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | start-two | 13.77 | 60.9 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 238.99 | 1715.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 396.88 | 3015.9 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | start-one | 241.25 | 1749.5 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | start-two | 247.36 | 1796.3 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 282.92 | 2077.3 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 440.05 | 3370.0 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | start-one | 274.05 | 1987.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | start-two | 281.40 | 2048.7 | 0.00 | 0 | 1/24 |
| report-Q14-100 | v47 | 440.70 | 3176.6 | 0.00 | 0 | 3/24 |
| report-Q14-100 | DuckDB | 962.11 | 7352.6 | 2.72 | 0 | 18/24 |
| report-Q14-100 | start-one | 414.59 | 2958.1 | 0.00 | 0 | 2/24 |
| report-Q14-100 | start-two | 402.82 | 2909.1 | 0.00 | 0 | 3/24 |
| report-Q15-100 | v47 | 522.58 | 3940.4 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 738.92 | 5712.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | start-one | 435.51 | 3179.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | start-two | 462.15 | 3436.6 | 0.00 | 0 | 0/24 |
| phrases8 | v47 | 30.07 | 170.2 | 0.00 | 0 | 0/24 |
| phrases8 | DuckDB | 40.44 | 251.9 | 0.00 | 0 | 0/24 |
| phrases8 | start-one | 34.69 | 199.0 | 0.00 | 0 | 0/24 |
| phrases8 | start-two | 32.78 | 183.4 | 0.00 | 0 | 0/24 |
| top8 | v47 | 33.30 | 166.8 | 0.00 | 0 | 0/24 |
| top8 | DuckDB | 40.72 | 261.4 | 0.00 | 0 | 0/24 |
| top8 | start-one | 37.03 | 193.5 | 0.00 | 0 | 0/24 |
| top8 | start-two | 36.81 | 178.5 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v47 | 118.54 | 726.9 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 173.00 | 1141.3 | 0.00 | 0 | 0/24 |
| exact-Title-8 | start-one | 122.02 | 768.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | start-two | 119.09 | 739.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 103.38 | 624.7 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 148.51 | 981.4 | 0.00 | 0 | 0/24 |
| exact-URL-8 | start-one | 114.39 | 694.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | start-two | 107.64 | 641.7 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v47 | 116.64 | 691.4 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | DuckDB | 160.96 | 1122.2 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | start-one | 116.69 | 702.7 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | start-two | 114.80 | 702.4 | 0.00 | 0 | 0/24 |
| short-be3-exact | v47 | 1.77 | 8.4 | 0.00 | 0 | 0/24 |
| short-be3-exact | DuckDB | 4.79 | 17.8 | 0.00 | 0 | 0/24 |
| short-be3-exact | start-one | 1.97 | 8.8 | 0.00 | 0 | 0/24 |
| short-be3-exact | start-two | 1.82 | 8.7 | 0.00 | 0 | 0/24 |
| self-many-exact | v47 | 36.45 | 241.3 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 43.15 | 295.1 | 0.00 | 0 | 0/24 |
| self-many-exact | start-one | 31.10 | 209.3 | 0.00 | 0 | 0/24 |
| self-many-exact | start-two | 34.22 | 235.8 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 16.01 | 103.4 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 26.40 | 162.5 | 0.00 | 0 | 0/24 |
| self-hot-group | start-one | 14.98 | 100.3 | 0.00 | 0 | 0/24 |
| self-hot-group | start-two | 14.67 | 99.6 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 52.32 | 359.5 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 51.13 | 347.2 | 0.00 | 0 | 0/24 |
| self-many-group | start-one | 53.70 | 349.7 | 0.00 | 0 | 0/24 |
| self-many-group | start-two | 52.70 | 355.0 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 13.59 | 92.7 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 20.33 | 124.8 | 0.00 | 0 | 0/24 |
| self-spread-group | start-one | 13.38 | 90.4 | 0.00 | 0 | 0/24 |
| self-spread-group | start-two | 14.10 | 95.8 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v47 | 3.13 | 16.1 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.28 | 11.5 | 0.00 | 0 | 0/24 |
| short-collisions-exact | start-one | 2.67 | 15.1 | 0.00 | 0 | 0/24 |
| short-collisions-exact | start-two | 2.79 | 15.5 | 0.00 | 0 | 0/24 |
| large-4-exact | v47 | 56.84 | 364.6 | 0.00 | 0 | 0/24 |
| large-4-exact | DuckDB | 46.16 | 317.6 | 0.00 | 0 | 0/24 |
| large-4-exact | start-one | 61.59 | 388.9 | 0.00 | 0 | 0/24 |
| large-4-exact | start-two | 62.08 | 396.4 | 0.00 | 0 | 0/24 |
| large-8-exact | v47 | 149.30 | 1010.1 | 0.00 | 0 | 0/24 |
| large-8-exact | DuckDB | 99.78 | 726.3 | 0.00 | 0 | 0/24 |
| large-8-exact | start-one | 144.02 | 993.7 | 0.00 | 0 | 0/24 |
| large-8-exact | start-two | 144.71 | 998.8 | 0.00 | 0 | 0/24 |
| large-17-group | v47 | 431.67 | 3172.8 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 255.34 | 1958.1 | 0.00 | 0 | 0/24 |
| large-17-group | start-one | 426.87 | 3093.3 | 0.00 | 0 | 0/24 |
| large-17-group | start-two | 411.86 | 2963.7 | 0.00 | 0 | 0/24 |
| large-27-exact | v47 | 867.09 | 6590.9 | 0.00 | 0 | 0/24 |
| large-27-exact | DuckDB | 352.29 | 2704.0 | 0.00 | 0 | 0/24 |
| large-27-exact | start-one | 765.97 | 5750.7 | 0.00 | 0 | 0/24 |
| large-27-exact | start-two | 809.56 | 6054.8 | 0.00 | 0 | 0/24 |

[starts48-a](starts48-a-stats.csv) · [starts48-b](starts48-b-stats.csv)
