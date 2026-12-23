## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [lend48-fault](lend48-fault.csv) · [Reader checksums](lend48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,718 | 0 | 255 | 0.00 |
| phrases100 | lend-one | 193,960 | 0 | 260 | 0.00 |
| phrases100 | lend-pages | 193,718 | 0 | 475 | 0.00 |
| phrases100 | lend-soon | 194,636 | 0 | 530 | 0.00 |
| phrases8 | v47 | 29,925 | 0 | 50 | 0.00 |
| phrases8 | lend-one | 30,330 | 0 | 50 | 0.00 |
| phrases8 | lend-pages | 30,462 | 0 | 40 | 0.00 |
| phrases8 | lend-soon | 30,931 | 0 | 35 | 0.00 |
| check-original | v47 | 105,414 | 0 | 140 | 0.00 |
| check-original | lend-one | 106,851 | 0 | 135 | 0.00 |
| check-original | lend-pages | 108,096 | 0 | 165 | 0.00 |
| check-original | lend-soon | 107,936 | 0 | 155 | 0.00 |
| check-titles | v47 | 69,798 | 0 | 110 | 0.00 |
| check-titles | lend-one | 70,642 | 0 | 95 | 0.00 |
| check-titles | lend-pages | 71,191 | 0 | 105 | 0.00 |
| check-titles | lend-soon | 72,204 | 0 | 115 | 0.00 |
| check-pages | v47 | 130,978 | 0 | 205 | 0.00 |
| check-pages | lend-one | 130,944 | 0 | 180 | 0.00 |
| check-pages | lend-pages | 131,040 | 0 | 190 | 0.00 |
| check-pages | lend-soon | 130,930 | 0 | 195 | 0.00 |
| check-visitors | v47 | 108,508 | 0 | 130 | 0.00 |
| check-visitors | lend-one | 108,520 | 0 | 150 | 0.00 |
| check-visitors | lend-pages | 108,539 | 0 | 180 | 0.00 |
| check-visitors | lend-soon | 108,543 | 0 | 125 | 0.00 |
| exact-URL-8 | v47 | 110,256 | 0 | 125 | 0.00 |
| exact-URL-8 | lend-one | 111,223 | 0 | 160 | 0.00 |
| exact-URL-8 | lend-pages | 112,437 | 0 | 155 | 0.00 |
| exact-URL-8 | lend-soon | 112,962 | 0 | 125 | 0.00 |
| exact-Title-8 | v47 | 90,576 | 0 | 115 | 0.00 |
| exact-Title-8 | lend-one | 91,860 | 0 | 130 | 0.00 |
| exact-Title-8 | lend-pages | 93,258 | 0 | 115 | 0.00 |
| exact-Title-8 | lend-soon | 93,446 | 0 | 125 | 0.00 |
| exact-Referer-8 | v47 | 128,302 | 0 | 160 | 0.00 |
| exact-Referer-8 | lend-one | 129,711 | 0 | 190 | 0.00 |
| exact-Referer-8 | lend-pages | 130,148 | 0 | 150 | 0.00 |
| exact-Referer-8 | lend-soon | 131,384 | 0 | 180 | 0.00 |

4 measured runs per cell.

