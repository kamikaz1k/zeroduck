# Worker scratch at the end of a successful request

Run separately from timing, 1 times per query. Results are compared to the corresponding DuckDB answers. Each cell is the mean resident MiB in the indicated region across all surviving worker mappings at that point. A zero can mean that a separate worker process has already exited. Each request has a new address space. Only the 656 MiB worker mappings remaining in the coordinator are included. Helpers with their own guarded mapping and the shared key and pair records are excluded. These are snapshots of page residency. They do not measure execution time, writes or page faults. [Linux mincore](https://man7.org/linux/man-pages/man2/mincore.2.html) · [One MiB bins](areas48-check.csv) · [Result checks](areas48-check.err)

| Query | Maps | Total | 0–16 | 16–32 | 32–160 | 160–288 | 288–416 | 416–544 | 544–592 | 592–656 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Minor version and OS | 8.0 | 38.20 | 0.00 | 0.00 | 24.35 | 1.43 | 0.03 | 0.03 | 0.19 | 12.18 |
| Original URL and search engine | 8.0 | 58.20 | 0.00 | 0.00 | 24.48 | 11.08 | 9.66 | 0.55 | 0.19 | 12.24 |
| Distinct original URLs | 8.0 | 21.84 | 0.00 | 0.00 | 0.64 | 11.18 | 9.43 | 0.56 | 0.03 | 0.00 |
| Q9 distinct users by region | 8.0 | 295.51 | 128.00 | 0.50 | 42.75 | 7.86 | 8.04 | 0.00 | 86.25 | 22.11 |
| Q38 Title ranking | 8.0 | 11.71 | 1.35 | 0.00 | 4.84 | 1.60 | 3.16 | 0.23 | 0.03 | 0.50 |
| NYC taxi | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Potential reuse between consecutive requests

Each candidate keeps the first N MiB at each listed offset for up to eight private workers. The resident total includes every query once. Coverage counts all resident pages in those ranges. Possible overlap uses the lesser of the two resident counts in each MiB for the same allocation ordinal across neighboring queries. This upper bound assumes those pages coincide. The first request starts fresh. The totals have no wraparound from last to first. They do not establish that any retained byte can safely be reused.

| Workload | Offsets in MiB | N | Budget MiB | Resident MiB | Covered MiB | Possible overlap MiB | Fraction |
|---|---|---:|---:|---:|---:|---:|---:|
