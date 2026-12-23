## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [late48-fault](late48-fault.csv) · [Reader checksums](late48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q11-100 | v47 | 34,809 | 0 | 75 | 0.00 |
| report-Q11-100 | first-late | 34,930 | 0 | 65 | 0.00 |
| report-Q11-100 | first-guide | 34,788 | 0 | 45 | 0.00 |
| report-Q14-100 | v47 | 272,245 | 0 | 325 | 0.00 |
| report-Q14-100 | first-late | 240,030 | 0 | 330 | 0.00 |
| report-Q14-100 | first-guide | 240,366 | 0 | 350 | 0.00 |
| report-Q9-100 | v47 | 199,884 | 0 | 425 | 0.00 |
| report-Q9-100 | first-late | 199,845 | 0 | 455 | 0.00 |
| report-Q9-100 | first-guide | 199,933 | 0 | 550 | 0.00 |
| degree-single | v47 | 18,374 | 0 | 35 | 0.00 |
| degree-single | first-late | 13,450 | 0 | 25 | 0.00 |
| degree-single | first-guide | 13,389 | 0 | 30 | 0.00 |
| degree-paired | v47 | 18,124 | 0 | 50 | 0.00 |
| degree-paired | first-late | 15,536 | 0 | 40 | 0.00 |
| degree-paired | first-guide | 15,622 | 0 | 40 | 0.00 |
| degree-unique | v47 | 18,076 | 0 | 40 | 0.00 |
| degree-unique | first-late | 16,800 | 0 | 35 | 0.00 |
| degree-unique | first-guide | 16,556 | 0 | 45 | 0.00 |
| degree-common | v47 | 8,610 | 0 | 5 | 0.00 |
| degree-common | first-late | 8,704 | 0 | 20 | 0.00 |
| degree-common | first-guide | 8,648 | 0 | 15 | 0.00 |
| distinct-wide | v47 | 7,509 | 0 | 15 | 0.00 |
| distinct-wide | first-late | 7,500 | 0 | 15 | 0.00 |
| distinct-wide | first-guide | 7,586 | 0 | 20 | 0.00 |
| distinct-hot | v47 | 7,514 | 0 | 20 | 0.00 |
| distinct-hot | first-late | 7,510 | 0 | 10 | 0.00 |
| distinct-hot | first-guide | 7,496 | 0 | 0 | 0.00 |

4 measured runs per cell.

