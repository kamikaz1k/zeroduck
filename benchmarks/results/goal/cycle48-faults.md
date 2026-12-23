## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [cycle48-fault](cycle48-fault.csv) · [Reader checksums](cycle48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 199,986 | 0 | 985 | 0.00 |
| report-Q9-100 | active-cache | 200,116 | 0 | 495 | 0.00 |
| report-Q9-100 | cycle-page | 200,204 | 0 | 405 | 0.00 |
| report-Q9-100 | cycle-probe | 199,816 | 0 | 1,010 | 2.57 |
| report-Q11-100 | v47 | 34,764 | 0 | 75 | 0.00 |
| report-Q11-100 | active-cache | 34,924 | 0 | 65 | 0.00 |
| report-Q11-100 | cycle-page | 35,252 | 0 | 80 | 0.00 |
| report-Q11-100 | cycle-probe | 35,021 | 0 | 65 | 0.00 |
| report-Q14-100 | v47 | 272,424 | 0 | 320 | 0.00 |
| report-Q14-100 | active-cache | 272,706 | 0 | 430 | 0.00 |
| report-Q14-100 | cycle-page | 272,688 | 0 | 630 | 0.00 |
| report-Q14-100 | cycle-probe | 272,722 | 0 | 455 | 0.00 |
| pairs-taxi | v47 | 177,946 | 0 | 430 | 0.00 |
| pairs-taxi | active-cache | 74,038 | 0 | 155 | 0.00 |
| pairs-taxi | cycle-page | 73,264 | 0 | 190 | 0.00 |
| pairs-taxi | cycle-probe | 79,073 | 0 | 150 | 0.00 |
| pairs-shuffled | v47 | 25,996 | 0 | 70 | 0.00 |
| pairs-shuffled | active-cache | 22,394 | 0 | 85 | 0.00 |
| pairs-shuffled | cycle-page | 22,383 | 0 | 65 | 0.00 |
| pairs-shuffled | cycle-probe | 24,159 | 0 | 110 | 0.00 |
| pairs-quantity | v47 | 196,585 | 0 | 785 | 0.00 |
| pairs-quantity | active-cache | 196,742 | 0 | 850 | 0.00 |
| pairs-quantity | cycle-page | 196,822 | 0 | 720 | 0.00 |
| pairs-quantity | cycle-probe | 196,784 | 0 | 2,615 | 0.00 |
| pairs-regions | v47 | 35,949 | 0 | 40 | 0.00 |
| pairs-regions | active-cache | 28,338 | 0 | 20 | 0.00 |
| pairs-regions | cycle-page | 27,834 | 0 | 30 | 0.00 |
| pairs-regions | cycle-probe | 28,056 | 0 | 25 | 0.00 |
| pairs-refresh | v47 | 34,736 | 0 | 70 | 0.00 |
| pairs-refresh | active-cache | 25,005 | 0 | 45 | 0.00 |
| pairs-refresh | cycle-page | 24,929 | 0 | 30 | 0.00 |
| pairs-refresh | cycle-probe | 25,662 | 0 | 35 | 0.00 |
| distinct-wide | v47 | 7,518 | 0 | 10 | 0.00 |
| distinct-wide | active-cache | 7,764 | 0 | 5 | 0.00 |
| distinct-wide | cycle-page | 7,774 | 0 | 10 | 0.00 |
| distinct-wide | cycle-probe | 7,764 | 0 | 10 | 0.00 |

4 measured runs per cell.

