## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [grow47-fault](grow47-fault.csv) · [Reader checksums](grow47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | v46 | 24,718 | 0 | 45 | 0.00 |
| original37 | grow-near | 24,878 | 0 | 35 | 0.00 |
| original38 | v46 | 13,974 | 0 | 20 | 0.00 |
| original38 | grow-near | 13,982 | 0 | 20 | 0.00 |
| phrases8 | v46 | 29,930 | 0 | 55 | 0.00 |
| phrases8 | grow-near | 29,930 | 0 | 40 | 0.00 |
| top8 | v46 | 30,044 | 0 | 50 | 0.00 |
| top8 | grow-near | 30,040 | 0 | 35 | 0.00 |
| phrases100 | v46 | 193,712 | 0 | 410 | 0.00 |
| phrases100 | grow-near | 202,392 | 0 | 405 | 0.00 |
| top100 | v46 | 193,826 | 0 | 915 | 0.00 |
| top100 | grow-near | 202,506 | 0 | 745 | 0.00 |
| report-Q14-100 | v46 | 272,204 | 0 | 345 | 0.00 |
| report-Q14-100 | grow-near | 280,915 | 0 | 295 | 0.00 |
| report-Q15-100 | v46 | 231,092 | 0 | 300 | 0.00 |
| report-Q15-100 | grow-near | 239,466 | 0 | 375 | 0.00 |
| self-many-group | v46 | 20,412 | 0 | 45 | 0.00 |
| self-many-group | grow-near | 20,411 | 0 | 30 | 0.00 |

4 measured runs per cell.

