## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [index48-fault](index48-fault.csv) · [Reader checksums](index48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 200,106 | 0 | 255 | 0.00 |
| report-Q9-100 | reduce-index | 175,408 | 0 | 270 | 0.00 |
| report-Q9-100 | reduce-offset | 183,665 | 0 | 260 | 0.00 |
| report-Q11-100 | v47 | 34,937 | 0 | 65 | 0.00 |
| report-Q11-100 | reduce-index | 33,400 | 0 | 55 | 0.00 |
| report-Q11-100 | reduce-offset | 33,740 | 0 | 50 | 0.00 |
| report-Q14-100 | v47 | 272,290 | 0 | 385 | 0.00 |
| report-Q14-100 | reduce-index | 260,083 | 0 | 385 | 0.00 |
| report-Q14-100 | reduce-offset | 264,168 | 0 | 370 | 0.00 |
| pairs-taxi | v47 | 183,441 | 0 | 375 | 0.00 |
| pairs-taxi | reduce-index | 161,300 | 0 | 405 | 0.00 |
| pairs-taxi | reduce-offset | 170,404 | 0 | 370 | 0.00 |
| pairs-shuffled | v47 | 25,736 | 0 | 35 | 0.00 |
| pairs-shuffled | reduce-index | 20,234 | 0 | 35 | 0.00 |
| pairs-shuffled | reduce-offset | 22,278 | 0 | 30 | 0.00 |
| pairs-quantity | v47 | 196,596 | 0 | 475 | 0.00 |
| pairs-quantity | reduce-index | 196,539 | 0 | 535 | 0.00 |
| pairs-quantity | reduce-offset | 196,598 | 0 | 765 | 0.00 |
| pairs-regions | v47 | 35,454 | 0 | 40 | 0.00 |
| pairs-regions | reduce-index | 32,538 | 0 | 30 | 0.00 |
| pairs-regions | reduce-offset | 33,473 | 0 | 30 | 0.00 |
| pairs-refresh | v47 | 34,726 | 0 | 60 | 0.00 |
| pairs-refresh | reduce-index | 31,791 | 0 | 60 | 0.00 |
| pairs-refresh | reduce-offset | 32,669 | 0 | 60 | 0.00 |
| distinct-wide | v47 | 7,519 | 0 | 5 | 0.00 |
| distinct-wide | reduce-index | 5,964 | 0 | 15 | 0.00 |
| distinct-wide | reduce-offset | 6,480 | 0 | 10 | 0.00 |

4 measured runs per cell.

