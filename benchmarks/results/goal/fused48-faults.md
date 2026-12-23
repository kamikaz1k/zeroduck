## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [fused48-fault](fused48-fault.csv) · [Reader checksums](fused48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,752 | 0 | 225 | 0.00 |
| phrases100 | direct-index-next | 193,710 | 0 | 200 | 0.00 |
| phrases100 | fused-sign | 170,465 | 0 | 205 | 0.00 |
| phrases100 | fused-once | 170,471 | 0 | 225 | 0.00 |
| top100 | v47 | 193,820 | 0 | 250 | 0.00 |
| top100 | direct-index-next | 193,836 | 0 | 230 | 0.00 |
| top100 | fused-sign | 193,804 | 0 | 235 | 0.00 |
| top100 | fused-once | 193,818 | 0 | 250 | 0.00 |
| report-Q9-100 | v47 | 199,852 | 0 | 385 | 0.00 |
| report-Q9-100 | direct-index-next | 175,241 | 0 | 370 | 0.00 |
| report-Q9-100 | fused-sign | 175,456 | 0 | 560 | 0.00 |
| report-Q9-100 | fused-once | 175,366 | 0 | 385 | 0.00 |
| report-Q14-100 | v47 | 272,282 | 0 | 485 | 0.00 |
| report-Q14-100 | direct-index-next | 260,111 | 0 | 335 | 0.00 |
| report-Q14-100 | fused-sign | 260,175 | 0 | 390 | 0.00 |
| report-Q14-100 | fused-once | 260,192 | 0 | 295 | 0.00 |
| report-Q15-100 | v47 | 231,112 | 0 | 400 | 0.00 |
| report-Q15-100 | direct-index-next | 230,708 | 0 | 260 | 0.00 |
| report-Q15-100 | fused-sign | 230,778 | 0 | 300 | 0.00 |
| report-Q15-100 | fused-once | 230,859 | 0 | 335 | 0.00 |
| report-Q11-100 | v47 | 35,018 | 0 | 50 | 0.00 |
| report-Q11-100 | direct-index-next | 33,226 | 0 | 80 | 0.00 |
| report-Q11-100 | fused-sign | 33,166 | 0 | 55 | 0.00 |
| report-Q11-100 | fused-once | 33,279 | 0 | 50 | 0.00 |
| pairs-taxi | v47 | 182,964 | 0 | 350 | 0.00 |
| pairs-taxi | direct-index-next | 160,394 | 0 | 365 | 0.00 |
| pairs-taxi | fused-sign | 161,226 | 0 | 540 | 0.00 |
| pairs-taxi | fused-once | 162,737 | 0 | 965 | 0.00 |
| pairs-quantity | v47 | 196,573 | 0 | 610 | 0.00 |
| pairs-quantity | direct-index-next | 196,371 | 0 | 685 | 0.00 |
| pairs-quantity | fused-sign | 196,442 | 0 | 715 | 0.00 |
| pairs-quantity | fused-once | 196,490 | 0 | 505 | 0.00 |
| pairs-shuffled | v47 | 25,720 | 0 | 50 | 0.00 |
| pairs-shuffled | direct-index-next | 20,284 | 0 | 40 | 0.00 |
| pairs-shuffled | fused-sign | 20,218 | 0 | 50 | 0.00 |
| pairs-shuffled | fused-once | 20,156 | 0 | 40 | 0.00 |

4 measured runs per cell.

