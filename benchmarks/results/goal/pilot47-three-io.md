### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 25.54 | 167.0 | 0.00 | 0 | 0/6 |
| Q2 count | page-match | 3.61 | 23.7 | 0.00 | 0 | 0/6 |
| Q2 count | page-order | 3.55 | 24.0 | 0.00 | 0 | 0/6 |

[pilot47-three](pilot47-three-stats.csv)
