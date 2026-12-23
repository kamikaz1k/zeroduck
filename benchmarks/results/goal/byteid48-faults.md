## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [byteid48-fault](byteid48-fault.csv) · [Reader checksums](byteid48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q11-100 | v47 | 34,750 | 0 | 80 | 0.00 |
| report-Q11-100 | id-refs | 31,160 | 0 | 75 | 0.00 |
| report-Q11-100 | id-full | 31,278 | 0 | 100 | 0.00 |
| report-Q14-100 | v47 | 272,212 | 0 | 290 | 0.00 |
| report-Q14-100 | id-refs | 271,019 | 0 | 300 | 0.00 |
| report-Q14-100 | id-full | 270,984 | 0 | 365 | 0.00 |
| report-Q15-100 | v47 | 230,742 | 0 | 340 | 0.00 |
| report-Q15-100 | id-refs | 230,826 | 0 | 240 | 0.00 |
| report-Q15-100 | id-full | 230,985 | 0 | 325 | 0.00 |
| phrases100 | v47 | 193,732 | 0 | 245 | 0.00 |
| phrases100 | id-refs | 193,764 | 0 | 235 | 0.00 |
| phrases100 | id-full | 193,758 | 0 | 220 | 0.00 |
| top100 | v47 | 193,819 | 0 | 260 | 0.00 |
| top100 | id-refs | 193,824 | 0 | 215 | 0.00 |
| top100 | id-full | 193,870 | 0 | 285 | 0.00 |
| mix-low | v47 | 21,688 | 0 | 45 | 0.00 |
| mix-low | id-refs | 21,678 | 0 | 45 | 0.00 |
| mix-low | id-full | 21,647 | 0 | 70 | 0.00 |
| mix-high | v47 | 21,680 | 0 | 60 | 0.00 |
| mix-high | id-refs | 21,632 | 0 | 65 | 0.00 |
| mix-high | id-full | 21,672 | 0 | 35 | 0.00 |
| mix-dense | v47 | 9,812 | 0 | 20 | 0.00 |
| mix-dense | id-refs | 9,816 | 0 | 20 | 0.00 |
| mix-dense | id-full | 9,849 | 0 | 30 | 0.00 |
| mix-long | v47 | 22,856 | 0 | 60 | 0.00 |
| mix-long | id-refs | 22,843 | 0 | 50 | 0.00 |
| mix-long | id-full | 22,964 | 0 | 70 | 0.00 |
| composite-one | v47 | 11,664 | 0 | 20 | 0.00 |
| composite-one | id-refs | 11,733 | 0 | 25 | 0.00 |
| composite-one | id-full | 11,782 | 0 | 30 | 0.00 |
| composite-hot | v47 | 1,482 | 0 | 0 | 0.00 |
| composite-hot | id-refs | 1,462 | 0 | 0 | 0.00 |
| composite-hot | id-full | 1,486 | 0 | 0 | 0.00 |

4 measured runs per cell.

