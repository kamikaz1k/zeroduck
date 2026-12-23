## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [window48-fault](window48-fault.csv) · [Reader checksums](window48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 199,957 | 0 | 315 | 0.00 |
| report-Q9-100 | active-cache | 199,992 | 0 | 310 | 0.00 |
| report-Q9-100 | active-page | 200,101 | 0 | 410 | 0.00 |
| report-Q9-100 | active-probe | 200,386 | 0 | 315 | 0.00 |
| report-Q11-100 | v47 | 34,621 | 0 | 45 | 0.00 |
| report-Q11-100 | active-cache | 35,098 | 0 | 40 | 0.00 |
| report-Q11-100 | active-page | 35,362 | 0 | 50 | 0.00 |
| report-Q11-100 | active-probe | 35,298 | 0 | 65 | 0.00 |
| report-Q14-100 | v47 | 272,245 | 0 | 355 | 0.00 |
| report-Q14-100 | active-cache | 272,356 | 0 | 595 | 0.00 |
| report-Q14-100 | active-page | 272,918 | 0 | 985 | 0.00 |
| report-Q14-100 | active-probe | 272,920 | 0 | 375 | 0.00 |
| pairs-taxi | v47 | 183,972 | 0 | 375 | 0.00 |
| pairs-taxi | active-cache | 73,367 | 0 | 175 | 0.00 |
| pairs-taxi | active-page | 102,230 | 0 | 215 | 0.00 |
| pairs-taxi | active-probe | 101,358 | 0 | 150 | 0.00 |
| pairs-shuffled | v47 | 25,730 | 0 | 60 | 0.00 |
| pairs-shuffled | active-cache | 22,390 | 0 | 40 | 0.00 |
| pairs-shuffled | active-page | 26,841 | 0 | 45 | 0.00 |
| pairs-shuffled | active-probe | 27,142 | 0 | 65 | 0.00 |
| pairs-quantity | v47 | 196,516 | 0 | 565 | 0.00 |
| pairs-quantity | active-cache | 196,691 | 0 | 440 | 0.00 |
| pairs-quantity | active-page | 196,794 | 0 | 640 | 0.00 |
| pairs-quantity | active-probe | 196,809 | 0 | 415 | 0.00 |
| pairs-regions | v47 | 34,729 | 0 | 55 | 0.00 |
| pairs-regions | active-cache | 28,332 | 0 | 25 | 0.00 |
| pairs-regions | active-page | 27,832 | 0 | 35 | 0.00 |
| pairs-regions | active-probe | 28,067 | 0 | 30 | 0.00 |
| pairs-refresh | v47 | 34,737 | 0 | 40 | 0.00 |
| pairs-refresh | active-cache | 25,004 | 0 | 30 | 0.00 |
| pairs-refresh | active-page | 25,382 | 0 | 25 | 0.00 |
| pairs-refresh | active-probe | 28,718 | 0 | 35 | 0.00 |
| distinct-wide | v47 | 7,516 | 0 | 20 | 0.00 |
| distinct-wide | active-cache | 7,770 | 0 | 10 | 0.00 |
| distinct-wide | active-page | 8,185 | 0 | 15 | 0.00 |
| distinct-wide | active-probe | 8,146 | 0 | 15 | 0.00 |

4 measured runs per cell.

