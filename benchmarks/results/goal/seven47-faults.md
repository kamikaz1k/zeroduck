## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [seven47-fault](seven47-fault.csv) · [Reader checksums](seven47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | v46 | 25,034 | 0 | 55 | 0.00 |
| original37 | grow-seven | 24,712 | 0 | 65 | 0.00 |
| original37 | grow-span | 25,060 | 0 | 60 | 0.00 |
| original38 | v46 | 13,962 | 0 | 15 | 0.00 |
| original38 | grow-seven | 13,980 | 0 | 25 | 0.00 |
| original38 | grow-span | 13,984 | 0 | 20 | 0.00 |
| phrases8 | v46 | 29,930 | 0 | 40 | 0.00 |
| phrases8 | grow-seven | 29,937 | 0 | 30 | 0.00 |
| phrases8 | grow-span | 29,952 | 0 | 80 | 0.00 |
| top8 | v46 | 30,053 | 0 | 60 | 0.00 |
| top8 | grow-seven | 30,038 | 0 | 65 | 0.00 |
| top8 | grow-span | 30,040 | 0 | 55 | 0.00 |
| phrases100 | v46 | 193,772 | 0 | 350 | 0.00 |
| phrases100 | grow-seven | 207,488 | 0 | 255 | 0.00 |
| phrases100 | grow-span | 207,517 | 0 | 290 | 0.00 |
| top100 | v46 | 193,795 | 0 | 220 | 0.00 |
| top100 | grow-seven | 207,576 | 0 | 235 | 0.00 |
| top100 | grow-span | 207,589 | 0 | 250 | 0.00 |
| report-Q14-100 | v46 | 272,446 | 0 | 440 | 0.00 |
| report-Q14-100 | grow-seven | 285,900 | 0 | 340 | 0.00 |
| report-Q14-100 | grow-span | 286,008 | 0 | 375 | 0.00 |
| report-Q15-100 | v46 | 230,930 | 0 | 335 | 0.00 |
| report-Q15-100 | grow-seven | 244,570 | 0 | 335 | 0.00 |
| report-Q15-100 | grow-span | 244,361 | 0 | 395 | 0.00 |
| self-many-group | v46 | 20,394 | 0 | 55 | 0.00 |
| self-many-group | grow-seven | 20,398 | 0 | 45 | 0.00 |
| self-many-group | grow-span | 20,402 | 0 | 70 | 0.00 |
| large-8-exact | v46 | 132,314 | 0 | 315 | 0.00 |
| large-8-exact | grow-seven | 132,378 | 0 | 400 | 0.00 |
| large-8-exact | grow-span | 131,650 | 0 | 345 | 0.00 |

4 measured runs per cell.

