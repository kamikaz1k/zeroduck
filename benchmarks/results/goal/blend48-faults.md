## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [blend48-fault](blend48-fault.csv) · [Reader checksums](blend48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | v46 | 24,920 | 0 | 40 | 0.00 |
| original37 | grow-seven | 24,868 | 0 | 35 | 0.00 |
| original37 | grow-blend | 24,578 | 0 | 30 | 0.00 |
| original38 | v46 | 13,968 | 0 | 20 | 0.00 |
| original38 | grow-seven | 14,000 | 0 | 15 | 0.00 |
| original38 | grow-blend | 13,832 | 0 | 40 | 0.00 |
| phrases8 | v46 | 29,934 | 0 | 55 | 0.00 |
| phrases8 | grow-seven | 29,931 | 0 | 50 | 0.00 |
| phrases8 | grow-blend | 29,924 | 0 | 55 | 0.00 |
| top8 | v46 | 30,050 | 0 | 60 | 0.00 |
| top8 | grow-seven | 30,040 | 0 | 55 | 0.00 |
| top8 | grow-blend | 30,033 | 0 | 50 | 0.00 |
| phrases100 | v46 | 193,732 | 0 | 735 | 0.00 |
| phrases100 | grow-seven | 207,504 | 0 | 645 | 0.00 |
| phrases100 | grow-blend | 207,516 | 0 | 690 | 0.00 |
| top100 | v46 | 193,870 | 0 | 410 | 0.00 |
| top100 | grow-seven | 207,592 | 0 | 675 | 0.00 |
| top100 | grow-blend | 207,572 | 0 | 1,100 | 0.00 |
| report-Q14-100 | v46 | 272,174 | 0 | 515 | 0.00 |
| report-Q14-100 | grow-seven | 286,226 | 0 | 700 | 0.00 |
| report-Q14-100 | grow-blend | 286,076 | 0 | 430 | 0.00 |
| report-Q15-100 | v46 | 230,782 | 0 | 325 | 0.00 |
| report-Q15-100 | grow-seven | 244,462 | 0 | 425 | 0.00 |
| report-Q15-100 | grow-blend | 244,706 | 0 | 490 | 0.00 |
| self-many-group | v46 | 20,409 | 0 | 50 | 0.00 |
| self-many-group | grow-seven | 20,404 | 0 | 50 | 0.00 |
| self-many-group | grow-blend | 20,418 | 0 | 30 | 0.00 |
| large-8-exact | v46 | 132,311 | 0 | 175 | 0.00 |
| large-8-exact | grow-seven | 132,378 | 0 | 200 | 0.00 |
| large-8-exact | grow-blend | 132,365 | 0 | 240 | 0.00 |

4 measured runs per cell.

