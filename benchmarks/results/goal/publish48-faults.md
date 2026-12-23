## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [publish48-fault](publish48-fault.csv) · [Reader checksums](publish48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,740 | 0 | 250 | 0.00 |
| phrases100 | publish-first | 193,726 | 0 | 190 | 0.00 |
| phrases100 | publish-sign | 170,490 | 0 | 220 | 0.00 |
| phrases100 | publish-dense | 170,098 | 0 | 250 | 0.00 |
| top100 | v47 | 193,791 | 0 | 240 | 0.00 |
| top100 | publish-first | 193,816 | 0 | 290 | 0.00 |
| top100 | publish-sign | 193,804 | 0 | 290 | 0.00 |
| top100 | publish-dense | 193,823 | 0 | 290 | 0.00 |
| exact-URL-8 | v47 | 110,292 | 0 | 420 | 0.00 |
| exact-URL-8 | publish-first | 110,282 | 0 | 150 | 0.00 |
| exact-URL-8 | publish-sign | 101,341 | 0 | 150 | 0.00 |
| exact-URL-8 | publish-dense | 101,363 | 0 | 200 | 0.00 |
| exact-Title-8 | v47 | 90,576 | 0 | 90 | 0.00 |
| exact-Title-8 | publish-first | 90,578 | 0 | 110 | 0.00 |
| exact-Title-8 | publish-sign | 85,230 | 0 | 110 | 0.00 |
| exact-Title-8 | publish-dense | 85,229 | 0 | 120 | 0.00 |
| exact-Referer-8 | v47 | 128,308 | 0 | 130 | 0.00 |
| exact-Referer-8 | publish-first | 128,320 | 0 | 140 | 0.00 |
| exact-Referer-8 | publish-sign | 119,069 | 0 | 150 | 0.00 |
| exact-Referer-8 | publish-dense | 119,076 | 0 | 130 | 0.00 |
| large-4-exact | v47 | 60,347 | 0 | 90 | 0.00 |
| large-4-exact | publish-first | 60,377 | 0 | 80 | 0.00 |
| large-4-exact | publish-sign | 60,308 | 0 | 90 | 0.00 |
| large-4-exact | publish-dense | 35,730 | 0 | 60 | 0.00 |
| large-17-exact | v47 | 207,330 | 0 | 210 | 0.00 |
| large-17-exact | publish-first | 207,331 | 0 | 330 | 0.00 |
| large-17-exact | publish-sign | 207,236 | 0 | 210 | 0.00 |
| large-17-exact | publish-dense | 102,784 | 0 | 180 | 0.00 |
| short-le3-exact | v47 | 757 | 0 | 0 | 0.00 |
| short-le3-exact | publish-first | 758 | 0 | 0 | 0.00 |
| short-le3-exact | publish-sign | 757 | 0 | 0 | 0.00 |
| short-le3-exact | publish-dense | 662 | 0 | 0 | 0.00 |
| self-hot-exact | v47 | 1,388 | 0 | 0 | 0.00 |
| self-hot-exact | publish-first | 1,389 | 0 | 10 | 0.00 |
| self-hot-exact | publish-sign | 1,391 | 0 | 0 | 0.00 |
| self-hot-exact | publish-dense | 1,386 | 0 | 0 | 0.00 |
| self-many-exact | v47 | 20,137 | 0 | 30 | 0.00 |
| self-many-exact | publish-first | 20,142 | 0 | 30 | 0.00 |
| self-many-exact | publish-sign | 20,123 | 0 | 50 | 0.00 |
| self-many-exact | publish-dense | 18,186 | 0 | 40 | 0.00 |
| self-dict-exact | v47 | 541 | 0 | 0 | 0.00 |
| self-dict-exact | publish-first | 539 | 0 | 0 | 0.00 |
| self-dict-exact | publish-sign | 545 | 0 | 0 | 0.00 |
| self-dict-exact | publish-dense | 538 | 0 | 0 | 0.00 |

5 measured runs per cell.

