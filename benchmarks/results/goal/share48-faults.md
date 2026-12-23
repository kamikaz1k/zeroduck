## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [share48-fault](share48-fault.csv) · [Reader checksums](share48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| check-pages | v47 | 131,038 | 0 | 280 | 0.00 |
| check-pages | share-one | 132,355 | 0 | 320 | 0.00 |
| check-pages | share-groups | 133,082 | 0 | 270 | 0.00 |
| check-pages | share-soon | 133,338 | 0 | 280 | 0.00 |
| check-visitors | v47 | 108,510 | 0 | 180 | 0.00 |
| check-visitors | share-one | 109,277 | 0 | 290 | 0.00 |
| check-visitors | share-groups | 109,865 | 0 | 190 | 0.00 |
| check-visitors | share-soon | 110,154 | 0 | 175 | 0.00 |
| check-country | v47 | 11,892 | 0 | 10 | 0.00 |
| check-country | share-one | 11,898 | 0 | 15 | 0.00 |
| check-country | share-groups | 11,898 | 0 | 20 | 0.00 |
| check-country | share-soon | 11,896 | 0 | 5 | 0.00 |
| check-minor | v47 | 12,818 | 0 | 15 | 0.00 |
| check-minor | share-one | 12,814 | 0 | 10 | 0.00 |
| check-minor | share-groups | 12,832 | 0 | 20 | 0.00 |
| check-minor | share-soon | 12,818 | 0 | 10 | 0.00 |
| check-source | v47 | 13,522 | 0 | 10 | 0.00 |
| check-source | share-one | 13,520 | 0 | 20 | 0.00 |
| check-source | share-groups | 13,518 | 0 | 10 | 0.00 |
| check-source | share-soon | 13,534 | 0 | 20 | 0.00 |
| report-Q14-8 | v47 | 46,696 | 0 | 60 | 0.00 |
| report-Q14-8 | share-one | 47,233 | 0 | 55 | 0.00 |
| report-Q14-8 | share-groups | 47,225 | 0 | 65 | 0.00 |
| report-Q14-8 | share-soon | 47,415 | 0 | 60 | 0.00 |
| report-Q15-8 | v47 | 59,281 | 0 | 60 | 0.00 |
| report-Q15-8 | share-one | 58,970 | 0 | 85 | 0.00 |
| report-Q15-8 | share-groups | 59,794 | 0 | 60 | 0.00 |
| report-Q15-8 | share-soon | 60,732 | 0 | 80 | 0.00 |
| report-Q14-100 | v47 | 272,354 | 0 | 320 | 0.00 |
| report-Q14-100 | share-one | 272,458 | 0 | 390 | 0.00 |
| report-Q14-100 | share-groups | 272,143 | 0 | 340 | 0.00 |
| report-Q14-100 | share-soon | 273,566 | 0 | 540 | 0.00 |
| report-Q15-100 | v47 | 230,862 | 0 | 250 | 0.00 |
| report-Q15-100 | share-one | 230,828 | 0 | 300 | 0.00 |
| report-Q15-100 | share-groups | 231,030 | 0 | 485 | 0.00 |
| report-Q15-100 | share-soon | 231,791 | 0 | 280 | 0.00 |

4 measured runs per cell.

