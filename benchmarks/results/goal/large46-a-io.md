### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| large-4-exact | DuckDB | 43.16 | 297.7 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-4 | 84.22 | 527.7 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-16 | 84.85 | 525.6 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-32 | 77.55 | 504.4 | 0.00 | 0 | 0/5 |
| large-4-exact | span-int | 97.77 | 646.6 | 0.00 | 0 | 0/5 |
| large-8-exact | DuckDB | 85.76 | 641.9 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-4 | 276.26 | 1934.2 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-16 | 251.22 | 1828.2 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-32 | 295.67 | 1987.6 | 0.00 | 0 | 0/5 |
| large-8-exact | span-int | 251.57 | 1813.8 | 0.00 | 0 | 0/5 |
| large-12-exact | DuckDB | 151.56 | 1147.0 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-4 | 484.97 | 3571.8 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-16 | 546.97 | 3984.6 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-32 | 617.49 | 4394.7 | 0.00 | 0 | 0/5 |
| large-12-exact | span-int | 447.88 | 3296.4 | 0.00 | 0 | 0/5 |
| large-17-exact | DuckDB | 275.53 | 2097.0 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-4 | 906.13 | 6787.4 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-16 | 1245.18 | 9379.4 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-32 | 1750.38 | 13157.3 | 0.00 | 0 | 0/5 |
| large-17-exact | span-int | 820.95 | 6223.3 | 0.00 | 0 | 0/5 |
| large-24-exact | DuckDB | 404.48 | 2986.7 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-4 | 1539.44 | 11682.3 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-16 | 2803.90 | 21445.7 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-32 | 3743.27 | 28741.3 | 0.00 | 0 | 0/5 |
| large-24-exact | span-int | 1441.79 | 11089.5 | 0.00 | 0 | 0/5 |
| large-27-exact | DuckDB | 642.96 | 4984.9 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-4 | 2816.83 | 21821.3 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-16 | 3499.74 | 27135.9 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-32 | 4564.92 | 35181.4 | 0.00 | 0 | 0/5 |
| large-27-exact | span-int | 2116.68 | 16111.4 | 0.00 | 0 | 0/5 |
| large-17-group | DuckDB | 395.88 | 3050.0 | 0.00 | 0 | 0/5 |
| large-17-group | tier-4 | 959.85 | 7090.7 | 0.00 | 0 | 0/5 |
| large-17-group | tier-16 | 1241.73 | 9304.9 | 0.00 | 0 | 0/5 |
| large-17-group | tier-32 | 2090.65 | 15806.8 | 0.00 | 0 | 0/5 |
| large-17-group | span-int | 814.78 | 6195.3 | 0.00 | 0 | 0/5 |

[large46-a](large46-a-stats.csv)
