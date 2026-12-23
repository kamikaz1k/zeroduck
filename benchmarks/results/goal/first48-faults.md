## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [first48-fault](first48-fault.csv) · [Reader checksums](first48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q11-100 | v47 | 34,896 | 0 | 65 | 0.00 |
| report-Q11-100 | first-measure | 34,812 | 0 | 75 | 0.00 |
| report-Q11-100 | first-check | 34,946 | 0 | 55 | 0.00 |
| report-Q14-100 | v47 | 272,589 | 0 | 340 | 0.00 |
| report-Q14-100 | first-measure | 240,200 | 0 | 330 | 0.00 |
| report-Q14-100 | first-check | 240,282 | 0 | 335 | 0.00 |
| report-Q9-100 | v47 | 200,018 | 0 | 310 | 0.00 |
| report-Q9-100 | first-measure | 199,886 | 0 | 415 | 0.00 |
| report-Q9-100 | first-check | 200,046 | 0 | 310 | 0.00 |
| degree-single | v47 | 18,216 | 0 | 35 | 0.00 |
| degree-single | first-measure | 11,982 | 0 | 25 | 0.00 |
| degree-single | first-check | 12,065 | 0 | 30 | 0.00 |
| degree-paired | v47 | 18,172 | 0 | 45 | 0.00 |
| degree-paired | first-measure | 15,244 | 0 | 35 | 0.00 |
| degree-paired | first-check | 15,263 | 0 | 20 | 0.00 |
| degree-unique | v47 | 18,254 | 0 | 15 | 0.00 |
| degree-unique | first-measure | 16,676 | 0 | 45 | 0.00 |
| degree-unique | first-check | 16,562 | 0 | 20 | 0.00 |
| degree-common | v47 | 8,712 | 0 | 15 | 0.00 |
| degree-common | first-measure | 8,774 | 0 | 0 | 0.00 |
| degree-common | first-check | 8,758 | 0 | 20 | 0.00 |
| distinct-wide | v47 | 7,502 | 0 | 10 | 0.00 |
| distinct-wide | first-measure | 7,506 | 0 | 5 | 0.00 |
| distinct-wide | first-check | 7,502 | 0 | 5 | 0.00 |
| distinct-hot | v47 | 7,487 | 0 | 10 | 0.00 |
| distinct-hot | first-measure | 7,500 | 0 | 10 | 0.00 |
| distinct-hot | first-check | 7,496 | 0 | 10 | 0.00 |

4 measured runs per cell.

