## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [hint47-fault](hint47-fault.csv) · [Reader checksums](hint47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-8 | tag-eight | 46,214 | 0 | 50 | 0.00 |
| report-Q9-8 | log-hint16 | 46,195 | 0 | 50 | 0.00 |
| report-Q9-8 | log-hint64 | 46,860 | 0 | 40 | 0.00 |
| report-Q9-8 | log-hint256 | 49,090 | 0 | 70 | 0.00 |
| report-Q9-8 | log-hint-fail | 45,657 | 0 | 60 | 0.00 |
| report-Q9-100 | tag-eight | 200,076 | 0 | 250 | 0.00 |
| report-Q9-100 | log-hint16 | 200,544 | 0 | 260 | 0.00 |
| report-Q9-100 | log-hint64 | 200,357 | 0 | 290 | 0.00 |
| report-Q9-100 | log-hint256 | 203,196 | 0 | 300 | 0.00 |
| report-Q9-100 | log-hint-fail | 200,179 | 0 | 300 | 0.00 |
| report-Q11-100 | tag-eight | 34,855 | 0 | 70 | 0.00 |
| report-Q11-100 | log-hint16 | 34,660 | 0 | 60 | 0.00 |
| report-Q11-100 | log-hint64 | 34,917 | 0 | 60 | 0.00 |
| report-Q11-100 | log-hint256 | 37,098 | 0 | 70 | 0.00 |
| report-Q11-100 | log-hint-fail | 34,945 | 0 | 70 | 0.00 |
| report-Q14-100 | tag-eight | 249,455 | 0 | 370 | 0.00 |
| report-Q14-100 | log-hint16 | 249,573 | 0 | 320 | 0.00 |
| report-Q14-100 | log-hint64 | 250,074 | 0 | 350 | 0.00 |
| report-Q14-100 | log-hint256 | 251,534 | 0 | 370 | 0.00 |
| report-Q14-100 | log-hint-fail | 249,514 | 0 | 330 | 0.00 |
| pairs-taxi | tag-eight | 180,348 | 0 | 390 | 0.00 |
| pairs-taxi | log-hint16 | 183,058 | 0 | 320 | 0.00 |
| pairs-taxi | log-hint64 | 184,442 | 0 | 300 | 0.00 |
| pairs-taxi | log-hint256 | 183,877 | 0 | 320 | 0.00 |
| pairs-taxi | log-hint-fail | 183,468 | 0 | 360 | 0.00 |
| pairs-shuffled | tag-eight | 26,485 | 0 | 30 | 0.00 |
| pairs-shuffled | log-hint16 | 25,763 | 0 | 40 | 0.00 |
| pairs-shuffled | log-hint64 | 26,254 | 0 | 50 | 0.00 |
| pairs-shuffled | log-hint256 | 26,788 | 0 | 90 | 0.00 |
| pairs-shuffled | log-hint-fail | 25,989 | 0 | 60 | 0.00 |
| distinct-hot | tag-eight | 7,509 | 0 | 10 | 0.00 |
| distinct-hot | log-hint16 | 7,655 | 0 | 20 | 0.00 |
| distinct-hot | log-hint64 | 8,320 | 0 | 20 | 0.00 |
| distinct-hot | log-hint256 | 11,280 | 0 | 10 | 0.00 |
| distinct-hot | log-hint-fail | 7,503 | 0 | 20 | 0.00 |
| distinct-wide | tag-eight | 7,486 | 0 | 0 | 0.00 |
| distinct-wide | log-hint16 | 7,644 | 0 | 10 | 0.00 |
| distinct-wide | log-hint64 | 8,342 | 0 | 20 | 0.00 |
| distinct-wide | log-hint256 | 11,271 | 0 | 10 | 0.00 |
| distinct-wide | log-hint-fail | 7,510 | 0 | 10 | 0.00 |
| pairs-refresh | tag-eight | 34,730 | 0 | 50 | 0.00 |
| pairs-refresh | log-hint16 | 34,936 | 0 | 40 | 0.00 |
| pairs-refresh | log-hint64 | 35,286 | 0 | 50 | 0.00 |
| pairs-refresh | log-hint256 | 36,329 | 0 | 50 | 0.00 |
| pairs-refresh | log-hint-fail | 34,734 | 0 | 50 | 0.00 |

5 measured runs per cell.

