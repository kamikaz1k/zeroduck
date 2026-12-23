### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| large-17-group | DuckDB | 476.20 | 3606.1 | 0.00 | 0 | 0/5 |
| large-17-group | tier-32 | 1886.87 | 13840.7 | 0.00 | 0 | 0/5 |
| large-17-group | tier-16 | 1500.48 | 11375.8 | 0.00 | 0 | 0/5 |
| large-17-group | tier-4 | 878.57 | 6681.5 | 0.00 | 0 | 0/5 |
| large-17-group | span-int | 857.26 | 6489.4 | 0.00 | 0 | 0/5 |
| large-27-exact | DuckDB | 511.01 | 3962.9 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-32 | 4905.64 | 38186.1 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-16 | 4579.73 | 35225.9 | 0.00 | 0 | 0/5 |
| large-27-exact | tier-4 | 2399.59 | 18351.4 | 0.00 | 0 | 0/5 |
| large-27-exact | span-int | 2130.82 | 16228.2 | 0.00 | 0 | 0/5 |
| large-24-exact | DuckDB | 408.59 | 3146.5 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-32 | 3715.35 | 28833.7 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-16 | 2611.35 | 20288.6 | 0.00 | 0 | 0/5 |
| large-24-exact | tier-4 | 1479.88 | 11391.6 | 0.00 | 0 | 0/5 |
| large-24-exact | span-int | 1446.49 | 10985.6 | 0.00 | 0 | 0/5 |
| large-17-exact | DuckDB | 247.70 | 1911.9 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-32 | 1796.49 | 13563.9 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-16 | 1381.90 | 10340.5 | 0.00 | 0 | 0/5 |
| large-17-exact | tier-4 | 987.67 | 7322.7 | 0.00 | 0 | 0/5 |
| large-17-exact | span-int | 900.31 | 6823.9 | 0.00 | 0 | 0/5 |
| large-12-exact | DuckDB | 259.35 | 2005.2 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-32 | 645.59 | 4605.0 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-16 | 536.62 | 3869.0 | 0.00 | 0 | 0/5 |
| large-12-exact | tier-4 | 489.86 | 3614.3 | 0.00 | 0 | 0/5 |
| large-12-exact | span-int | 442.77 | 3146.7 | 0.00 | 0 | 0/5 |
| large-8-exact | DuckDB | 94.09 | 698.9 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-32 | 244.45 | 1713.6 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-16 | 273.22 | 1855.5 | 0.00 | 0 | 0/5 |
| large-8-exact | tier-4 | 261.23 | 1802.4 | 0.00 | 0 | 0/5 |
| large-8-exact | span-int | 258.04 | 1857.6 | 0.00 | 0 | 0/5 |
| large-4-exact | DuckDB | 42.74 | 298.3 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-32 | 77.03 | 491.6 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-16 | 90.18 | 579.5 | 0.00 | 0 | 0/5 |
| large-4-exact | tier-4 | 86.34 | 548.3 | 0.00 | 0 | 0/5 |
| large-4-exact | span-int | 87.93 | 563.9 | 0.00 | 0 | 0/5 |

[large46-b](large46-b-stats.csv)
