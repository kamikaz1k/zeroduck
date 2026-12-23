## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [claim48-fault](claim48-fault.csv) · [Reader checksums](claim48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q15-100 | v47 | 230,839 | 0 | 270 | 0.00 |
| report-Q15-100 | claim-base | 230,916 | 0 | 265 | 0.00 |
| report-Q15-100 | claim-both | 230,817 | 0 | 290 | 0.00 |
| report-Q15-8 | v47 | 59,262 | 0 | 70 | 0.00 |
| report-Q15-8 | claim-base | 58,760 | 0 | 75 | 0.00 |
| report-Q15-8 | claim-both | 59,044 | 0 | 80 | 0.00 |
| mix-high | v47 | 21,635 | 0 | 45 | 0.00 |
| mix-high | claim-base | 21,644 | 0 | 45 | 0.00 |
| mix-high | claim-both | 21,634 | 0 | 45 | 0.00 |
| mix-dense | v47 | 9,818 | 0 | 25 | 0.00 |
| mix-dense | claim-base | 9,838 | 0 | 15 | 0.00 |
| mix-dense | claim-both | 9,795 | 0 | 10 | 0.00 |
| mix-many | v47 | 22,504 | 0 | 65 | 0.00 |
| mix-many | claim-base | 22,499 | 0 | 60 | 0.00 |
| mix-many | claim-both | 22,488 | 0 | 55 | 0.00 |
| mix-long | v47 | 22,812 | 0 | 55 | 0.00 |
| mix-long | claim-base | 22,946 | 0 | 60 | 0.00 |
| mix-long | claim-both | 22,962 | 0 | 65 | 0.00 |
| composite-wide | v47 | 30,252 | 0 | 60 | 0.00 |
| composite-wide | claim-base | 30,294 | 0 | 75 | 0.00 |
| composite-wide | claim-both | 30,326 | 0 | 80 | 0.00 |
| composite-one | v47 | 11,644 | 0 | 25 | 0.00 |
| composite-one | claim-base | 11,642 | 0 | 30 | 0.00 |
| composite-one | claim-both | 11,654 | 0 | 0 | 0.00 |
| composite-sparse | v47 | 8,962 | 0 | 5 | 0.00 |
| composite-sparse | claim-base | 9,002 | 0 | 10 | 0.00 |
| composite-sparse | claim-both | 9,014 | 0 | 10 | 0.00 |
| phrases100 | v47 | 193,747 | 0 | 260 | 0.00 |
| phrases100 | claim-base | 193,766 | 0 | 305 | 0.00 |
| phrases100 | claim-both | 193,742 | 0 | 345 | 0.00 |
| top100 | v47 | 193,830 | 0 | 245 | 0.00 |
| top100 | claim-base | 193,816 | 0 | 320 | 0.00 |
| top100 | claim-both | 193,844 | 0 | 405 | 0.00 |
| report-Q14-100 | v47 | 272,224 | 0 | 330 | 0.00 |
| report-Q14-100 | claim-base | 272,403 | 0 | 320 | 0.00 |
| report-Q14-100 | claim-both | 272,352 | 0 | 340 | 0.00 |

4 measured runs per cell.

