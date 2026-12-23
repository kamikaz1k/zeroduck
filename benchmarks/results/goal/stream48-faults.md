## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [stream48-fault](stream48-fault.csv) · [Reader checksums](stream48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q11-100 | v47 | 34,504 | 0 | 100 | 0.00 |
| report-Q11-100 | stream-direct | 34,546 | 0 | 95 | 0.00 |
| report-Q11-100 | stream-runs | 34,329 | 0 | 60 | 0.00 |
| report-Q14-100 | v47 | 272,390 | 0 | 945 | 0.00 |
| report-Q14-100 | stream-direct | 272,381 | 0 | 390 | 0.00 |
| report-Q14-100 | stream-runs | 272,399 | 0 | 405 | 0.00 |
| report-Q15-100 | v47 | 230,836 | 0 | 430 | 0.00 |
| report-Q15-100 | stream-direct | 230,856 | 0 | 435 | 0.00 |
| report-Q15-100 | stream-runs | 230,749 | 0 | 790 | 0.00 |
| phrases100 | v47 | 193,786 | 0 | 335 | 0.00 |
| phrases100 | stream-direct | 193,726 | 0 | 270 | 0.00 |
| phrases100 | stream-runs | 193,696 | 0 | 285 | 0.00 |
| top100 | v47 | 193,797 | 0 | 310 | 0.00 |
| top100 | stream-direct | 193,786 | 0 | 265 | 0.00 |
| top100 | stream-runs | 193,832 | 0 | 440 | 0.00 |
| mix-low | v47 | 21,726 | 0 | 75 | 0.00 |
| mix-low | stream-direct | 21,678 | 0 | 55 | 0.00 |
| mix-low | stream-runs | 21,690 | 0 | 75 | 0.00 |
| mix-high | v47 | 21,642 | 0 | 65 | 0.00 |
| mix-high | stream-direct | 21,660 | 0 | 80 | 0.00 |
| mix-high | stream-runs | 21,672 | 0 | 70 | 0.00 |
| mix-dense | v47 | 9,800 | 0 | 70 | 0.00 |
| mix-dense | stream-direct | 9,882 | 0 | 30 | 0.00 |
| mix-dense | stream-runs | 9,918 | 0 | 15 | 0.00 |
| mix-long | v47 | 22,953 | 0 | 65 | 0.00 |
| mix-long | stream-direct | 22,970 | 0 | 75 | 0.00 |
| mix-long | stream-runs | 22,928 | 0 | 65 | 0.00 |
| composite-one | v47 | 11,637 | 0 | 30 | 0.00 |
| composite-one | stream-direct | 11,697 | 0 | 25 | 0.00 |
| composite-one | stream-runs | 11,686 | 0 | 35 | 0.00 |
| composite-hot | v47 | 1,469 | 0 | 10 | 0.00 |
| composite-hot | stream-direct | 1,474 | 0 | 0 | 0.00 |
| composite-hot | stream-runs | 1,476 | 0 | 0 | 0.00 |

4 measured runs per cell.

