## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [starts48-fault](starts48-fault.csv) · [Reader checksums](starts48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | v47 | 24,875 | 0 | 35 | 0.00 |
| original37 | start-one | 36,427 | 0 | 65 | 0.00 |
| original37 | start-two | 26,184 | 0 | 25 | 0.00 |
| original37 | ahead-next | 24,557 | 0 | 35 | 0.00 |
| original37 | ahead-two | 26,200 | 0 | 45 | 0.00 |
| original38 | v47 | 13,989 | 0 | 25 | 0.00 |
| original38 | start-one | 14,543 | 0 | 25 | 0.00 |
| original38 | start-two | 13,996 | 0 | 25 | 0.00 |
| original38 | ahead-next | 13,994 | 0 | 15 | 0.00 |
| original38 | ahead-two | 14,004 | 0 | 20 | 0.00 |
| phrases100 | v47 | 193,742 | 0 | 240 | 0.00 |
| phrases100 | start-one | 204,442 | 0 | 220 | 0.00 |
| phrases100 | start-two | 200,537 | 0 | 215 | 0.00 |
| phrases100 | ahead-next | 193,742 | 0 | 200 | 0.00 |
| phrases100 | ahead-two | 200,531 | 0 | 240 | 0.00 |
| top100 | v47 | 193,856 | 0 | 270 | 0.00 |
| top100 | start-one | 204,543 | 0 | 340 | 0.00 |
| top100 | start-two | 200,625 | 0 | 235 | 0.00 |
| top100 | ahead-next | 193,855 | 0 | 205 | 0.00 |
| top100 | ahead-two | 200,643 | 0 | 315 | 0.00 |
| report-Q14-100 | v47 | 272,262 | 0 | 400 | 0.00 |
| report-Q14-100 | start-one | 283,120 | 0 | 375 | 0.00 |
| report-Q14-100 | start-two | 279,144 | 0 | 340 | 0.00 |
| report-Q14-100 | ahead-next | 272,275 | 0 | 520 | 0.00 |
| report-Q14-100 | ahead-two | 279,113 | 0 | 330 | 0.00 |
| report-Q15-100 | v47 | 230,919 | 0 | 250 | 0.00 |
| report-Q15-100 | start-one | 241,238 | 0 | 280 | 0.00 |
| report-Q15-100 | start-two | 237,464 | 0 | 515 | 0.00 |
| report-Q15-100 | ahead-next | 230,857 | 0 | 295 | 0.00 |
| report-Q15-100 | ahead-two | 237,644 | 0 | 260 | 0.00 |
| self-many-group | v47 | 20,412 | 0 | 50 | 0.00 |
| self-many-group | start-one | 20,323 | 0 | 40 | 0.00 |
| self-many-group | start-two | 20,424 | 0 | 30 | 0.00 |
| self-many-group | ahead-next | 20,404 | 0 | 35 | 0.00 |
| self-many-group | ahead-two | 20,425 | 0 | 40 | 0.00 |
| large-8-exact | v47 | 132,328 | 0 | 250 | 0.00 |
| large-8-exact | start-one | 132,365 | 0 | 195 | 0.00 |
| large-8-exact | start-two | 132,363 | 0 | 165 | 0.00 |
| large-8-exact | ahead-next | 132,314 | 0 | 170 | 0.00 |
| large-8-exact | ahead-two | 132,356 | 0 | 215 | 0.00 |

4 measured runs per cell.

