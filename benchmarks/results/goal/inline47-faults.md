## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [inline47-faults](inline47-faults.csv) · [Reader checksums](inline47-faults.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| large-4-exact | span-int | 99,100 | 0 | 135 | 0.00 |
| large-4-exact | inline-seven | 131,348 | 0 | 195 | 0.00 |
| large-12-exact | span-int | 165,693 | 0 | 200 | 0.00 |
| large-12-exact | inline-seven | 132,863 | 0 | 180 | 0.00 |
| large-24-exact | span-int | 265,605 | 0 | 615 | 0.00 |
| large-24-exact | inline-seven | 135,100 | 0 | 240 | 0.00 |
| phrases100 | span-int | 207,480 | 0 | 480 | 0.00 |
| phrases100 | inline-seven | 172,539 | 0 | 235 | 0.00 |
| short-le4-exact | span-int | 8,672 | 0 | 45 | 0.00 |
| short-le4-exact | inline-seven | 15,554 | 0 | 65 | 0.00 |
| self-many-exact | span-int | 21,640 | 0 | 40 | 0.00 |
| self-many-exact | inline-seven | 20,009 | 0 | 35 | 0.00 |
| exact-Title-8 | span-int | 94,328 | 0 | 125 | 0.00 |
| exact-Title-8 | inline-seven | 90,890 | 0 | 130 | 0.00 |

4 measured runs per cell.

