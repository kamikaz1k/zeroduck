## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [marker48-fault](marker48-fault.csv) · [Reader checksums](marker48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,719 | 0 | 260 | 0.00 |
| phrases100 | exact-slim | 181,948 | 0 | 180 | 0.00 |
| phrases100 | exact-sign | 170,478 | 0 | 200 | 0.00 |
| phrases100 | exact-dense | 170,123 | 0 | 210 | 0.00 |
| top100 | v47 | 193,805 | 0 | 240 | 0.00 |
| top100 | exact-slim | 193,792 | 0 | 230 | 0.00 |
| top100 | exact-sign | 193,823 | 0 | 210 | 0.00 |
| top100 | exact-dense | 193,816 | 0 | 240 | 0.00 |
| exact-URL-8 | v47 | 110,257 | 0 | 130 | 0.00 |
| exact-URL-8 | exact-slim | 105,767 | 0 | 130 | 0.00 |
| exact-URL-8 | exact-sign | 101,333 | 0 | 110 | 0.00 |
| exact-URL-8 | exact-dense | 101,345 | 0 | 120 | 0.00 |
| exact-Title-8 | v47 | 90,575 | 0 | 100 | 0.00 |
| exact-Title-8 | exact-slim | 87,883 | 0 | 140 | 0.00 |
| exact-Title-8 | exact-sign | 85,245 | 0 | 100 | 0.00 |
| exact-Title-8 | exact-dense | 85,208 | 0 | 100 | 0.00 |
| exact-Referer-8 | v47 | 128,318 | 0 | 130 | 0.00 |
| exact-Referer-8 | exact-slim | 123,670 | 0 | 160 | 0.00 |
| exact-Referer-8 | exact-sign | 119,063 | 0 | 140 | 0.00 |
| exact-Referer-8 | exact-dense | 119,076 | 0 | 110 | 0.00 |
| large-4-exact | v47 | 60,331 | 0 | 100 | 0.00 |
| large-4-exact | exact-slim | 60,319 | 0 | 140 | 0.00 |
| large-4-exact | exact-sign | 60,320 | 0 | 170 | 0.00 |
| large-4-exact | exact-dense | 35,781 | 0 | 90 | 0.00 |
| large-17-exact | v47 | 207,329 | 0 | 390 | 0.00 |
| large-17-exact | exact-slim | 207,240 | 0 | 220 | 0.00 |
| large-17-exact | exact-sign | 207,240 | 0 | 260 | 0.00 |
| large-17-exact | exact-dense | 102,794 | 0 | 190 | 0.00 |
| short-le3-exact | v47 | 751 | 0 | 0 | 0.00 |
| short-le3-exact | exact-slim | 759 | 0 | 0 | 0.00 |
| short-le3-exact | exact-sign | 758 | 0 | 0 | 0.00 |
| short-le3-exact | exact-dense | 670 | 0 | 0 | 0.00 |
| self-hot-exact | v47 | 1,396 | 0 | 10 | 0.00 |
| self-hot-exact | exact-slim | 1,391 | 0 | 0 | 0.00 |
| self-hot-exact | exact-sign | 1,389 | 0 | 10 | 0.00 |
| self-hot-exact | exact-dense | 1,393 | 0 | 10 | 0.00 |
| self-many-exact | v47 | 20,132 | 0 | 40 | 0.00 |
| self-many-exact | exact-slim | 20,131 | 0 | 40 | 0.00 |
| self-many-exact | exact-sign | 20,133 | 0 | 50 | 0.00 |
| self-many-exact | exact-dense | 18,172 | 0 | 30 | 0.00 |
| self-dict-exact | v47 | 543 | 0 | 0 | 0.00 |
| self-dict-exact | exact-slim | 543 | 0 | 0 | 0.00 |
| self-dict-exact | exact-sign | 551 | 0 | 0 | 0.00 |
| self-dict-exact | exact-dense | 543 | 0 | 0 | 0.00 |

5 measured runs per cell.

