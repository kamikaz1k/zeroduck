## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [active48-fault](active48-fault.csv) · [Reader checksums](active48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 200,144 | 0 | 230 | 0.00 |
| report-Q9-100 | pair-raw | 199,808 | 0 | 295 | 0.00 |
| report-Q9-100 | pair-span | 199,713 | 0 | 495 | 0.00 |
| report-Q9-100 | active-cache | 199,974 | 0 | 300 | 0.00 |
| report-Q9-100 | active-span | 200,104 | 0 | 295 | 0.00 |
| report-Q11-100 | v47 | 34,622 | 0 | 100 | 0.00 |
| report-Q11-100 | pair-raw | 34,813 | 0 | 65 | 0.00 |
| report-Q11-100 | pair-span | 34,822 | 0 | 60 | 0.00 |
| report-Q11-100 | active-cache | 34,804 | 0 | 55 | 0.00 |
| report-Q11-100 | active-span | 34,919 | 0 | 65 | 0.00 |
| report-Q14-100 | v47 | 272,578 | 0 | 290 | 0.00 |
| report-Q14-100 | pair-raw | 272,288 | 0 | 300 | 0.00 |
| report-Q14-100 | pair-span | 272,331 | 0 | 355 | 0.00 |
| report-Q14-100 | active-cache | 272,472 | 0 | 300 | 0.00 |
| report-Q14-100 | active-span | 272,576 | 0 | 355 | 0.00 |
| pairs-taxi | v47 | 182,966 | 0 | 375 | 0.00 |
| pairs-taxi | pair-raw | 183,865 | 0 | 335 | 0.00 |
| pairs-taxi | pair-span | 184,604 | 0 | 400 | 0.00 |
| pairs-taxi | active-cache | 71,604 | 0 | 120 | 0.00 |
| pairs-taxi | active-span | 72,811 | 0 | 120 | 0.00 |
| pairs-shuffled | v47 | 25,996 | 0 | 45 | 0.00 |
| pairs-shuffled | pair-raw | 25,720 | 0 | 50 | 0.00 |
| pairs-shuffled | pair-span | 25,236 | 0 | 55 | 0.00 |
| pairs-shuffled | active-cache | 22,392 | 0 | 50 | 0.00 |
| pairs-shuffled | active-span | 22,385 | 0 | 45 | 0.00 |
| pairs-quantity | v47 | 196,582 | 0 | 555 | 0.00 |
| pairs-quantity | pair-raw | 196,570 | 0 | 430 | 0.00 |
| pairs-quantity | pair-span | 196,344 | 0 | 400 | 0.00 |
| pairs-quantity | active-cache | 196,667 | 0 | 520 | 0.00 |
| pairs-quantity | active-span | 196,776 | 0 | 470 | 0.00 |
| pairs-regions | v47 | 35,838 | 0 | 35 | 0.00 |
| pairs-regions | pair-raw | 35,576 | 0 | 35 | 0.00 |
| pairs-regions | pair-span | 35,674 | 0 | 45 | 0.00 |
| pairs-regions | active-cache | 28,435 | 0 | 35 | 0.00 |
| pairs-regions | active-span | 28,264 | 0 | 30 | 0.00 |
| pairs-refresh | v47 | 34,638 | 0 | 55 | 0.00 |
| pairs-refresh | pair-raw | 34,724 | 0 | 75 | 0.00 |
| pairs-refresh | pair-span | 34,662 | 0 | 80 | 0.00 |
| pairs-refresh | active-cache | 24,992 | 0 | 65 | 0.00 |
| pairs-refresh | active-span | 24,878 | 0 | 50 | 0.00 |
| distinct-wide | v47 | 7,511 | 0 | 15 | 0.00 |
| distinct-wide | pair-raw | 7,512 | 0 | 0 | 0.00 |
| distinct-wide | pair-span | 7,502 | 0 | 0 | 0.00 |
| distinct-wide | active-cache | 7,754 | 0 | 10 | 0.00 |
| distinct-wide | active-span | 7,751 | 0 | 10 | 0.00 |

4 measured runs per cell.

