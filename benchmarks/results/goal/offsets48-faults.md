## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [offsets48-fault](offsets48-fault.csv) · [Reader checksums](offsets48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,706 | 0 | 315 | 0.00 |
| phrases100 | stream-direct | 193,763 | 0 | 240 | 0.00 |
| phrases100 | ahead-next | 193,704 | 0 | 315 | 0.00 |
| phrases100 | direct-next | 193,762 | 0 | 255 | 0.00 |
| top100 | v47 | 193,830 | 0 | 200 | 0.00 |
| top100 | stream-direct | 193,820 | 0 | 345 | 0.00 |
| top100 | ahead-next | 193,759 | 0 | 310 | 0.00 |
| top100 | direct-next | 193,796 | 0 | 320 | 0.00 |
| report-Q14-100 | v47 | 272,518 | 0 | 420 | 0.00 |
| report-Q14-100 | stream-direct | 272,313 | 0 | 340 | 0.00 |
| report-Q14-100 | ahead-next | 272,370 | 0 | 355 | 0.00 |
| report-Q14-100 | direct-next | 272,373 | 0 | 345 | 0.00 |
| report-Q15-100 | v47 | 230,997 | 0 | 420 | 0.00 |
| report-Q15-100 | stream-direct | 230,972 | 0 | 275 | 0.00 |
| report-Q15-100 | ahead-next | 231,094 | 0 | 290 | 0.00 |
| report-Q15-100 | direct-next | 231,070 | 0 | 355 | 0.00 |
| report-Q11-100 | v47 | 34,875 | 0 | 55 | 0.00 |
| report-Q11-100 | stream-direct | 34,768 | 0 | 70 | 0.00 |
| report-Q11-100 | ahead-next | 34,930 | 0 | 95 | 0.00 |
| report-Q11-100 | direct-next | 34,644 | 0 | 85 | 0.00 |
| self-many-group | v47 | 20,418 | 0 | 55 | 0.00 |
| self-many-group | stream-direct | 20,414 | 0 | 40 | 0.00 |
| self-many-group | ahead-next | 20,414 | 0 | 35 | 0.00 |
| self-many-group | direct-next | 20,418 | 0 | 40 | 0.00 |
| self-spread-group | v47 | 1,672 | 0 | 10 | 0.00 |
| self-spread-group | stream-direct | 1,672 | 0 | 0 | 0.00 |
| self-spread-group | ahead-next | 1,677 | 0 | 10 | 0.00 |
| self-spread-group | direct-next | 1,672 | 0 | 5 | 0.00 |
| large-8-exact | v47 | 132,326 | 0 | 155 | 0.00 |
| large-8-exact | stream-direct | 132,308 | 0 | 170 | 0.00 |
| large-8-exact | ahead-next | 132,322 | 0 | 190 | 0.00 |
| large-8-exact | direct-next | 132,314 | 0 | 155 | 0.00 |

4 measured runs per cell.

