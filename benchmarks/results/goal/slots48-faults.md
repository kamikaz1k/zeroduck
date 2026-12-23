## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [slots48-fault](slots48-fault.csv) · [Reader checksums](slots48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q15-100 | v47 | 231,124 | 0 | 305 | 0.00 |
| report-Q15-100 | slots-four | 222,832 | 0 | 275 | 0.00 |
| report-Q15-100 | slots-two | 219,906 | 0 | 320 | 0.00 |
| report-Q15-100 | slots-one | 228,506 | 0 | 285 | 0.00 |
| report-Q15-8 | v47 | 59,272 | 0 | 75 | 0.00 |
| report-Q15-8 | slots-four | 51,226 | 0 | 75 | 0.00 |
| report-Q15-8 | slots-two | 47,142 | 0 | 70 | 0.00 |
| report-Q15-8 | slots-one | 45,107 | 0 | 60 | 0.00 |
| mix-high | v47 | 21,683 | 0 | 85 | 0.00 |
| mix-high | slots-four | 13,526 | 0 | 40 | 0.00 |
| mix-high | slots-two | 11,598 | 0 | 25 | 0.00 |
| mix-high | slots-one | 26,022 | 0 | 85 | 0.00 |
| mix-dense | v47 | 9,771 | 0 | 30 | 0.00 |
| mix-dense | slots-four | 7,434 | 0 | 20 | 0.00 |
| mix-dense | slots-two | 4,884 | 0 | 0 | 0.00 |
| mix-dense | slots-one | 3,010 | 0 | 5 | 0.00 |
| mix-many | v47 | 22,570 | 0 | 60 | 0.00 |
| mix-many | slots-four | 14,355 | 0 | 35 | 0.00 |
| mix-many | slots-two | 11,136 | 0 | 25 | 0.00 |
| mix-many | slots-one | 17,018 | 0 | 40 | 0.00 |
| mix-long | v47 | 22,816 | 0 | 50 | 0.00 |
| mix-long | slots-four | 14,755 | 0 | 30 | 0.00 |
| mix-long | slots-two | 12,816 | 0 | 25 | 0.00 |
| mix-long | slots-one | 27,208 | 0 | 75 | 0.00 |
| composite-wide | v47 | 30,301 | 0 | 75 | 0.00 |
| composite-wide | slots-four | 21,994 | 0 | 50 | 0.00 |
| composite-wide | slots-two | 43,731 | 0 | 75 | 0.00 |
| composite-wide | slots-one | 72,648 | 0 | 165 | 0.00 |
| composite-one | v47 | 11,646 | 0 | 30 | 0.00 |
| composite-one | slots-four | 11,736 | 0 | 20 | 0.00 |
| composite-one | slots-two | 11,692 | 0 | 30 | 0.00 |
| composite-one | slots-one | 11,684 | 0 | 30 | 0.00 |
| composite-sparse | v47 | 9,021 | 0 | 15 | 0.00 |
| composite-sparse | slots-four | 9,022 | 0 | 15 | 0.00 |
| composite-sparse | slots-two | 9,026 | 0 | 25 | 0.00 |
| composite-sparse | slots-one | 9,022 | 0 | 10 | 0.00 |

4 measured runs per cell.

