## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [head48-fault](head48-fault.csv) · [Reader checksums](head48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| top100 | v47 | 193,818 | 0 | 230 | 0.00 |
| top100 | rank-head | 182,125 | 0 | 215 | 0.00 |
| original37 | v47 | 24,726 | 0 | 40 | 0.00 |
| original37 | rank-head | 23,997 | 0 | 30 | 0.00 |
| original38 | v47 | 13,984 | 0 | 25 | 0.00 |
| original38 | rank-head | 13,904 | 0 | 15 | 0.00 |
| top8 | v47 | 30,038 | 0 | 40 | 0.00 |
| top8 | rank-head | 28,635 | 0 | 40 | 0.00 |
| self-spread-group | v47 | 1,675 | 0 | 10 | 0.00 |
| self-spread-group | rank-head | 1,672 | 0 | 0 | 0.00 |
| self-many-group | v47 | 20,403 | 0 | 85 | 0.00 |
| self-many-group | rank-head | 20,403 | 0 | 75 | 0.00 |
| large-17-group | v47 | 207,624 | 0 | 435 | 0.00 |
| large-17-group | rank-head | 207,614 | 0 | 1,070 | 0.00 |
| phrases100 | v47 | 193,734 | 0 | 250 | 0.00 |
| phrases100 | rank-head | 193,734 | 0 | 310 | 0.00 |
| report-Q14-100 | v47 | 272,378 | 0 | 380 | 0.00 |
| report-Q14-100 | rank-head | 272,423 | 0 | 480 | 0.00 |
| report-Q15-100 | v47 | 230,880 | 0 | 250 | 0.00 |
| report-Q15-100 | rank-head | 231,130 | 0 | 315 | 0.00 |

4 measured runs per cell.

