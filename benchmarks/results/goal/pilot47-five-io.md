### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 26.46 | 168.7 | 0.00 | 0 | 0/20 |
| Q2 count | page-offsets | 3.35 | 22.3 | 0.00 | 0 | 0/20 |
| Q2 count | page-marker | 3.37 | 22.7 | 0.00 | 0 | 0/20 |
| Q2 count | page-compared | 3.56 | 24.0 | 0.00 | 0 | 0/20 |
| Q2 count | page-order | 3.30 | 22.2 | 0.00 | 0 | 0/20 |

[pilot47-five](pilot47-five-stats.csv)
