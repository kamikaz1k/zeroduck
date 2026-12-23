## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [slim47-fault](slim47-fault.csv) · [Reader checksums](slim47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-8 | v46 | 46,352 | 0 | 55 | 0.00 |
| report-Q9-8 | log-slim | 44,749 | 0 | 45 | 0.00 |
| report-Q9-8 | log-tight | 44,148 | 0 | 60 | 0.00 |
| report-Q9-8 | log-bulk | 44,830 | 0 | 65 | 0.00 |
| report-Q9-100 | v46 | 199,756 | 0 | 325 | 0.00 |
| report-Q9-100 | log-slim | 178,823 | 0 | 245 | 0.00 |
| report-Q9-100 | log-tight | 178,824 | 0 | 220 | 0.00 |
| report-Q9-100 | log-bulk | 178,610 | 0 | 350 | 0.00 |
| report-Q11-100 | v46 | 34,818 | 0 | 65 | 0.00 |
| report-Q11-100 | log-slim | 33,240 | 0 | 55 | 0.00 |
| report-Q11-100 | log-tight | 33,504 | 0 | 75 | 0.00 |
| report-Q11-100 | log-bulk | 33,473 | 0 | 80 | 0.00 |
| report-Q14-100 | v46 | 272,293 | 0 | 480 | 0.00 |
| report-Q14-100 | log-slim | 261,498 | 0 | 315 | 0.00 |
| report-Q14-100 | log-tight | 261,672 | 0 | 300 | 0.00 |
| report-Q14-100 | log-bulk | 262,181 | 0 | 700 | 0.00 |
| pairs-taxi | v46 | 179,728 | 0 | 385 | 0.00 |
| pairs-taxi | log-slim | 154,193 | 0 | 280 | 0.00 |
| pairs-taxi | log-tight | 152,297 | 0 | 280 | 0.00 |
| pairs-taxi | log-bulk | 151,331 | 0 | 265 | 0.00 |
| pairs-shuffled | v46 | 25,993 | 0 | 50 | 0.00 |
| pairs-shuffled | log-slim | 21,284 | 0 | 85 | 0.00 |
| pairs-shuffled | log-tight | 22,315 | 0 | 60 | 0.00 |
| pairs-shuffled | log-bulk | 22,834 | 0 | 65 | 0.00 |
| distinct-hot | v46 | 7,442 | 0 | 20 | 0.00 |
| distinct-hot | log-slim | 6,346 | 0 | 5 | 0.00 |
| distinct-hot | log-tight | 6,298 | 0 | 10 | 0.00 |
| distinct-hot | log-bulk | 6,940 | 0 | 10 | 0.00 |
| distinct-wide | v46 | 7,514 | 0 | 5 | 0.00 |
| distinct-wide | log-slim | 6,508 | 0 | 10 | 0.00 |
| distinct-wide | log-tight | 6,502 | 0 | 10 | 0.00 |
| distinct-wide | log-bulk | 7,044 | 0 | 10 | 0.00 |
| pairs-refresh | v46 | 34,726 | 0 | 55 | 0.00 |
| pairs-refresh | log-slim | 31,194 | 0 | 30 | 0.00 |
| pairs-refresh | log-tight | 31,230 | 0 | 70 | 0.00 |
| pairs-refresh | log-bulk | 31,592 | 0 | 50 | 0.00 |
| pairs-regions | v46 | 35,559 | 0 | 50 | 0.00 |
| pairs-regions | log-slim | 34,125 | 0 | 30 | 0.00 |
| pairs-regions | log-tight | 34,904 | 0 | 20 | 0.00 |
| pairs-regions | log-bulk | 35,112 | 0 | 35 | 0.00 |

4 measured runs per cell.

