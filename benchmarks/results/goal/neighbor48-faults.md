## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [neighbor48-fault](neighbor48-fault.csv) · [Reader checksums](neighbor48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,707 | 0 | 370 | 0.00 |
| phrases100 | neighbor-set | 193,711 | 0 | 690 | 0.00 |
| phrases100 | neighbor-wide | 193,708 | 0 | 580 | 0.00 |
| phrases100 | neighbor-all | 193,701 | 0 | 1,440 | 0.00 |
| top100 | v47 | 193,818 | 0 | 470 | 0.00 |
| top100 | neighbor-set | 193,799 | 0 | 590 | 0.00 |
| top100 | neighbor-wide | 193,858 | 0 | 690 | 0.00 |
| top100 | neighbor-all | 193,774 | 0 | 340 | 0.00 |
| exact-URL-8 | v47 | 110,271 | 0 | 280 | 0.00 |
| exact-URL-8 | neighbor-set | 110,272 | 0 | 180 | 0.00 |
| exact-URL-8 | neighbor-wide | 110,266 | 0 | 230 | 0.00 |
| exact-URL-8 | neighbor-all | 110,268 | 0 | 240 | 0.00 |
| exact-Title-8 | v47 | 90,586 | 0 | 220 | 0.00 |
| exact-Title-8 | neighbor-set | 90,560 | 0 | 250 | 0.00 |
| exact-Title-8 | neighbor-wide | 90,576 | 0 | 150 | 0.00 |
| exact-Title-8 | neighbor-all | 90,577 | 0 | 110 | 0.00 |
| exact-Referer-8 | v47 | 128,325 | 0 | 340 | 0.00 |
| exact-Referer-8 | neighbor-set | 128,320 | 0 | 270 | 0.00 |
| exact-Referer-8 | neighbor-wide | 128,314 | 0 | 180 | 0.00 |
| exact-Referer-8 | neighbor-all | 128,303 | 0 | 220 | 0.00 |
| large-4-exact | v47 | 60,345 | 0 | 120 | 0.00 |
| large-4-exact | neighbor-set | 60,334 | 0 | 110 | 0.00 |
| large-4-exact | neighbor-wide | 60,352 | 0 | 110 | 0.00 |
| large-4-exact | neighbor-all | 60,351 | 0 | 100 | 0.00 |
| large-17-exact | v47 | 207,329 | 0 | 560 | 0.00 |
| large-17-exact | neighbor-set | 207,331 | 0 | 1,180 | 0.00 |
| large-17-exact | neighbor-wide | 207,328 | 0 | 490 | 0.00 |
| large-17-exact | neighbor-all | 207,326 | 0 | 530 | 0.00 |
| short-le3-exact | v47 | 774 | 0 | 0 | 0.00 |
| short-le3-exact | neighbor-set | 806 | 0 | 0 | 0.00 |
| short-le3-exact | neighbor-wide | 758 | 0 | 0 | 0.00 |
| short-le3-exact | neighbor-all | 771 | 0 | 0 | 0.00 |
| self-hot-exact | v47 | 1,388 | 0 | 0 | 0.00 |
| self-hot-exact | neighbor-set | 1,389 | 0 | 10 | 0.00 |
| self-hot-exact | neighbor-wide | 1,389 | 0 | 0 | 0.00 |
| self-hot-exact | neighbor-all | 1,390 | 0 | 0 | 0.00 |
| self-many-exact | v47 | 20,123 | 0 | 130 | 0.00 |
| self-many-exact | neighbor-set | 20,131 | 0 | 180 | 0.00 |
| self-many-exact | neighbor-wide | 20,131 | 0 | 60 | 0.00 |
| self-many-exact | neighbor-all | 20,130 | 0 | 30 | 0.00 |
| self-dict-exact | v47 | 548 | 0 | 0 | 0.00 |
| self-dict-exact | neighbor-set | 551 | 0 | 0 | 0.00 |
| self-dict-exact | neighbor-wide | 548 | 0 | 0 | 0.00 |
| self-dict-exact | neighbor-all | 546 | 0 | 0 | 0.00 |

5 measured runs per cell.

