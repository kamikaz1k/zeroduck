## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [offset48-fault](offset48-fault.csv) · [Reader checksums](offset48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q11-100 | v47 | 34,666 | 0 | 35 | 0.00 |
| report-Q11-100 | offset-four | 34,774 | 0 | 35 | 0.00 |
| report-Q11-100 | offset-eight | 34,894 | 0 | 65 | 0.00 |
| report-Q14-100 | v47 | 272,318 | 0 | 535 | 0.00 |
| report-Q14-100 | offset-four | 272,286 | 0 | 490 | 0.00 |
| report-Q14-100 | offset-eight | 272,305 | 0 | 570 | 0.00 |
| report-Q15-100 | v47 | 231,019 | 0 | 285 | 0.00 |
| report-Q15-100 | offset-four | 230,936 | 0 | 525 | 0.00 |
| report-Q15-100 | offset-eight | 230,880 | 0 | 350 | 0.00 |
| phrases100 | v47 | 193,726 | 0 | 225 | 0.00 |
| phrases100 | offset-four | 193,754 | 0 | 230 | 0.00 |
| phrases100 | offset-eight | 193,748 | 0 | 210 | 0.00 |
| top100 | v47 | 193,834 | 0 | 360 | 0.00 |
| top100 | offset-four | 193,804 | 0 | 365 | 0.00 |
| top100 | offset-eight | 193,764 | 0 | 260 | 0.00 |
| mix-low | v47 | 21,642 | 0 | 40 | 0.00 |
| mix-low | offset-four | 21,628 | 0 | 55 | 0.00 |
| mix-low | offset-eight | 21,660 | 0 | 55 | 0.00 |
| mix-high | v47 | 21,730 | 0 | 90 | 0.00 |
| mix-high | offset-four | 21,728 | 0 | 75 | 0.00 |
| mix-high | offset-eight | 21,726 | 0 | 65 | 0.00 |
| mix-dense | v47 | 9,910 | 0 | 20 | 0.00 |
| mix-dense | offset-four | 9,862 | 0 | 25 | 0.00 |
| mix-dense | offset-eight | 9,836 | 0 | 15 | 0.00 |
| mix-long | v47 | 22,942 | 0 | 70 | 0.00 |
| mix-long | offset-four | 22,872 | 0 | 45 | 0.00 |
| mix-long | offset-eight | 22,844 | 0 | 50 | 0.00 |
| composite-one | v47 | 11,764 | 0 | 30 | 0.00 |
| composite-one | offset-four | 11,885 | 0 | 25 | 0.00 |
| composite-one | offset-eight | 11,974 | 0 | 40 | 0.00 |
| composite-hot | v47 | 1,472 | 0 | 5 | 0.00 |
| composite-hot | offset-four | 1,474 | 0 | 0 | 0.00 |
| composite-hot | offset-eight | 1,468 | 0 | 0 | 0.00 |

4 measured runs per cell.

