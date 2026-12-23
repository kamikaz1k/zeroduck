## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [header46-cost](header46-cost.csv) · [Reader checksums](header46-cost.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases8 | span-int | 29,934 | 0 | 30 | 0.00 |
| phrases8 | set-header | 28,514 | 0 | 55 | 0.00 |
| phrases8 | set-bit | 27,136 | 0 | 55 | 0.00 |
| phrases100 | span-int | 207,489 | 0 | 220 | 0.00 |
| phrases100 | set-header | 195,700 | 0 | 265 | 0.00 |
| phrases100 | set-bit | 184,246 | 0 | 195 | 0.00 |
| exact-URL-8 | span-int | 144,278 | 0 | 170 | 0.00 |
| exact-URL-8 | set-header | 139,801 | 0 | 155 | 0.00 |
| exact-URL-8 | set-bit | 135,371 | 0 | 160 | 0.00 |
| exact-Title-8 | span-int | 94,306 | 0 | 150 | 0.00 |
| exact-Title-8 | set-header | 91,656 | 0 | 115 | 0.00 |
| exact-Title-8 | set-bit | 88,980 | 0 | 115 | 0.00 |
| self-many-exact | span-int | 21,648 | 0 | 50 | 0.00 |
| self-many-exact | set-header | 21,640 | 0 | 35 | 0.00 |
| self-many-exact | set-bit | 21,641 | 0 | 30 | 0.00 |
| self-spread-exact | span-int | 1,392 | 0 | 10 | 0.00 |
| self-spread-exact | set-header | 1,391 | 0 | 15 | 0.00 |
| self-spread-exact | set-bit | 1,392 | 0 | 15 | 0.00 |

4 measured runs per cell.

### [near46-cost](near46-cost.csv) · [Reader checksums](near46-cost.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | span-int | 24,906 | 0 | 50 | 0.00 |
| original37 | slot-near | 24,900 | 0 | 40 | 0.00 |
| original37 | slot-double | 24,730 | 0 | 45 | 0.00 |
| original37 | slot-twin | 26,212 | 0 | 50 | 0.00 |
| original37 | slot-eight | 33,056 | 0 | 50 | 0.00 |
| original37 | slot-sixteen | 49,440 | 0 | 75 | 0.00 |
| original38 | span-int | 13,990 | 0 | 25 | 0.00 |
| original38 | slot-near | 13,996 | 0 | 10 | 0.00 |
| original38 | slot-double | 14,005 | 0 | 20 | 0.00 |
| original38 | slot-twin | 14,000 | 0 | 15 | 0.00 |
| original38 | slot-eight | 22,135 | 0 | 40 | 0.00 |
| original38 | slot-sixteen | 36,970 | 0 | 70 | 0.00 |
| phrases8 | span-int | 29,941 | 0 | 35 | 0.00 |
| phrases8 | slot-near | 29,937 | 0 | 60 | 0.00 |
| phrases8 | slot-double | 29,942 | 0 | 25 | 0.00 |
| phrases8 | slot-twin | 40,121 | 0 | 50 | 0.00 |
| phrases8 | slot-eight | 37,280 | 0 | 70 | 0.00 |
| phrases8 | slot-sixteen | 53,604 | 0 | 115 | 0.00 |
| phrases100 | span-int | 207,486 | 0 | 275 | 0.00 |
| phrases100 | slot-near | 174,724 | 0 | 265 | 0.00 |
| phrases100 | slot-double | 166,535 | 0 | 210 | 0.00 |
| phrases100 | slot-twin | 166,540 | 0 | 210 | 0.00 |
| phrases100 | slot-eight | 207,495 | 0 | 275 | 0.00 |
| phrases100 | slot-sixteen | 205,862 | 0 | 335 | 0.00 |
| top100 | span-int | 207,582 | 0 | 285 | 0.00 |
| top100 | slot-near | 174,814 | 0 | 340 | 0.00 |
| top100 | slot-double | 166,608 | 0 | 230 | 0.00 |
| top100 | slot-twin | 166,628 | 0 | 195 | 0.00 |
| top100 | slot-eight | 207,592 | 0 | 290 | 0.00 |
| top100 | slot-sixteen | 205,916 | 0 | 325 | 0.00 |
| self-many-group | span-int | 21,933 | 0 | 45 | 0.00 |
| self-many-group | slot-near | 20,956 | 0 | 25 | 0.00 |
| self-many-group | slot-double | 20,283 | 0 | 40 | 0.00 |
| self-many-group | slot-twin | 20,288 | 0 | 25 | 0.00 |
| self-many-group | slot-eight | 26,302 | 0 | 55 | 0.00 |
| self-many-group | slot-sixteen | 38,888 | 0 | 80 | 0.00 |

4 measured runs per cell.

